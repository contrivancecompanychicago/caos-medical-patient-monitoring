import json
import os
from pathlib import Path
from threading import Lock


class Audit:
    def __init__(self, path: Path):
        self.path = path
        self.lock = Lock()

    def check(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.lock, self.path.open("a", encoding="utf-8"):
            pass

    def append(self, event: dict):
        line = json.dumps(event, allow_nan=False, separators=(",", ":")) + "\n"
        with self.lock, self.path.open("a", encoding="utf-8") as file:
            file.write(line)
            file.flush()
            os.fsync(file.fileno())
