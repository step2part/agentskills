"""CPU-schonender Polling-Watcher mit Lock-Datei."""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path

from .analyzer import process_all
from .config import Repository
from .scanner import scan_inboxes

LOGGER = logging.getLogger(__name__)


class WatchLock:
    def __init__(self, path: Path):
        self.path = path

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with self.path.open("x", encoding="utf-8") as handle:
                handle.write(json.dumps({"pid": __import__("os").getpid()}))
        except FileExistsError as exc:
            raise RuntimeError(f"Watcher-Lock ist bereits vorhanden: {self.path}") from exc
        return self

    def __exit__(self, exc_type, exc, tb):
        self.path.unlink(missing_ok=True)


def watch(repo: Repository, *, once: bool = False) -> None:
    lock = WatchLock(repo.system_dir / "locks" / "watch.lock")
    with lock:
        LOGGER.info("Watcher gestartet")
        try:
            while True:
                report = scan_inboxes(repo)
                if report.records:
                    results = process_all(repo)
                    for result in results:
                        LOGGER.info("%s: %s", result.decision, result.message)
                if once:
                    return
                time.sleep(repo.config.polling_fallback_seconds)
        except KeyboardInterrupt:
            LOGGER.info("Watcher kontrolliert beendet")
