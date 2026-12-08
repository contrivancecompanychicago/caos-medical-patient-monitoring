# Architecture

Single-process development service: Pydantic validation → pure demonstration rule
evaluation → append JSONL event → update in-memory latest alerts → broadcast event.
The audit write precedes acknowledgement. Server timestamps and UUIDs identify
events; a process-local lock serializes writes and state transitions. If audit
writing fails, submission returns 503 without updating state. A failed write
may leave incomplete audit data; there is no transactional recovery.

Active alerts reflect the last accepted sample per synthetic stream and clear
when its rule no longer matches. State is lost on restart; the audit is not
replayed. Stream IDs and subscriber counts are bounded; WebSocket queues drop
oldest events on overflow and do not replay history. Client messages are ignored.
The audit is append-only by application convention, not tamper-proof; storage
growth, rotation, retention, and disaster recovery are not implemented.

Run one worker on a local development machine only. Readiness checks audit file
access, not storage durability, dependencies, or clinical safety.
