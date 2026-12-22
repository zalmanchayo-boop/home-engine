"""Optional in-process HomeWorth scheduler. Off unless HOMEWORTH_AUTO_SCHEDULER=true."""
from __future__ import annotations

import threading
import time

from ..config import auto_scheduler_enabled
from .cron import run_due_jobs

CHECK_SECONDS = 15 * 60
_STARTED = False
_LOCK = threading.Lock()


def _loop() -> None:
    while True:
        try:
            run_due_jobs()
        except Exception:
            pass
        time.sleep(CHECK_SECONDS)


def start_scheduler() -> bool:
    global _STARTED
    if not auto_scheduler_enabled():
        return False
    with _LOCK:
        if _STARTED:
            return True
        thread = threading.Thread(target=_loop, daemon=True, name="hw-auto-scheduler")
        thread.start()
        _STARTED = True
        return True
