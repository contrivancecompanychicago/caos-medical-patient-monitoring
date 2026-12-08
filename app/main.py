import asyncio
from contextlib import asynccontextmanager, suppress
from datetime import UTC, datetime
from uuid import uuid4

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.alerts import evaluate
from app.audit import Audit
from app.config import Settings
from app.schemas import Alert, Telemetry

NOTICE = "UNVALIDATED SYNTHETIC DEVELOPMENT ONLY — NOT FOR CLINICAL USE"


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings.from_env()
    audit = Audit(config.audit_path)
    active: dict[str, list[Alert]] = {}
    subscribers: set[asyncio.Queue] = set()

    @asynccontextmanager
    async def lifespan(_app):
        await run_in_threadpool(audit.check)
        yield

    api = FastAPI(
        title="CAOS Medical Patient Monitoring System",
        version="0.1.0",
        description=NOTICE,
        lifespan=lifespan,
    )
    lock = asyncio.Lock()

    @api.exception_handler(RequestValidationError)
    async def invalid_input(_request, _error):
        # Do not echo arbitrary rejected input.
        return JSONResponse(status_code=422, content={"detail": "Invalid synthetic telemetry"})

    @api.get("/health")
    async def health():
        return {"status": "ok", "notice": NOTICE}

    @api.get("/ready")
    async def ready():
        try:
            await run_in_threadpool(audit.check)
        except OSError:
            raise HTTPException(503, "Audit unavailable") from None
        return {"status": "ready", "notice": NOTICE}

    @api.post("/api/v1/telemetry", status_code=201)
    async def submit(sample: Telemetry):
        alerts = evaluate(sample, config)
        event = {
            "event_id": str(uuid4()),
            "timestamp": datetime.now(UTC).isoformat(),
            "type": "synthetic.telemetry.accepted",
            "notice": NOTICE,
            "telemetry": sample.model_dump(),
            "alerts": [alert.model_dump() for alert in alerts],
        }
        async with lock:
            if sample.stream_id not in active and len(active) >= config.max_streams:
                raise HTTPException(429, "Simulation stream limit reached")
            try:
                await run_in_threadpool(audit.append, event)
            except OSError:
                raise HTTPException(503, "Audit unavailable") from None
            active[sample.stream_id] = alerts
            for queue in subscribers:
                if queue.full():
                    queue.get_nowait()
                queue.put_nowait(event)
        return event

    @api.get("/api/v1/alerts/active")
    async def get_alerts():
        async with lock:
            return {
                "notice": NOTICE,
                "alerts": [a.model_dump() for group in active.values() for a in group],
            }

    @api.websocket("/ws/telemetry")
    async def stream(socket: WebSocket):
        if len(subscribers) >= config.max_streams:
            await socket.close(code=1013)
            return
        queue: asyncio.Queue = asyncio.Queue(maxsize=32)
        subscribers.add(queue)
        try:
            await socket.accept()
        except BaseException:
            subscribers.discard(queue)
            raise

        async def send():
            while True:
                await socket.send_json(await queue.get())

        async def receive():
            while True:
                message = await socket.receive()
                if message["type"] == "websocket.disconnect":
                    return

        tasks = [asyncio.create_task(send()), asyncio.create_task(receive())]
        try:
            done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for task in done:
                task.result()
        except (WebSocketDisconnect, RuntimeError):
            pass
        finally:
            subscribers.discard(queue)
            for task in tasks:
                task.cancel()
            for task in tasks:
                with suppress(asyncio.CancelledError, WebSocketDisconnect, RuntimeError):
                    await task

    return api


app = create_app()
