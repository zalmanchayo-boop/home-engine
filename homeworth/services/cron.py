"""Idempotent HomeWorth cron runner. Period keys use America/New_York."""
from __future__ import annotations

from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from ..store import claim_cron_run, finish_cron_run, last_cron_run, list_cron_runs, record_cron_dry_run
from .digest import send_due_digests
from .intro import send_due_intro_sequence
from .lo_alerts import iso_week_key, send_daily_recaps, send_weekly_recaps
from .market_pulse import send_due_market_pulses

ET = ZoneInfo("America/New_York")
JOBS = ("intro_sequence", "monthly_digest", "market_pulse", "lo_daily", "lo_weekly")


def now_et(when: datetime | None = None) -> datetime:
    if when is None:
        return datetime.now(ET)
    if when.tzinfo is None:
        return when.replace(tzinfo=ET)
    return when.astimezone(ET)


def period_key_for(job: str, when: datetime | None = None) -> str:
    current = now_et(when)
    if job in {"monthly_digest", "market_pulse"}:
        return f"{current.year:04d}-{current.month:02d}"
    if job == "lo_weekly":
        return iso_week_key(current.date())
    return current.date().isoformat()


def due_jobs(when: datetime | None = None) -> list[str]:
    current = now_et(when)
    due: list[str] = []
    minutes = current.hour * 60 + current.minute
    if minutes >= 8 * 60:
        due.append("lo_daily")
    if current.weekday() == 0 and minutes >= 8 * 60 + 15:
        due.append("lo_weekly")
    if minutes >= 9 * 60:
        due.append("intro_sequence")
    if current.day == 1 and minutes >= 9 * 60 + 30:
        due.append("monthly_digest")
    if current.day >= 15 and minutes >= 9 * 60 + 30:
        due.append("market_pulse")
    return due


def _run_job_body(job: str, *, dry_run: bool, http_post=None, when: datetime | None = None) -> dict[str, Any]:
    current = now_et(when)
    if job == "intro_sequence":
        return send_due_intro_sequence(dry_run=dry_run, http_post=http_post, when=current)
    if job == "monthly_digest":
        month = f"{current.year:04d}-{current.month:02d}"
        return send_due_digests(month, dry_run=dry_run, http_post=http_post)
    if job == "market_pulse":
        month = f"{current.year:04d}-{current.month:02d}"
        return send_due_market_pulses(month, dry_run=dry_run, http_post=http_post)
    if job == "lo_daily":
        return send_daily_recaps(dry_run=dry_run, day=current.date(), http_post=http_post)
    if job == "lo_weekly":
        return send_weekly_recaps(dry_run=dry_run, week_ending=current.date(), http_post=http_post)
    raise ValueError("unknown_job")


def run_job(
    job: str,
    *,
    dry_run: bool = False,
    http_post=None,
    when: datetime | None = None,
) -> dict[str, Any]:
    job = str(job or "").strip()
    if job == "all":
        results = {
            name: run_job(name, dry_run=dry_run, http_post=http_post, when=when) for name in JOBS
        }
        failed = any(not row.get("ok") for row in results.values())
        return {"ok": not failed, "job": "all", "dry_run": dry_run, "results": results}
    if job not in JOBS:
        return {"ok": False, "error": "unknown_job", "job": job}
    period = period_key_for(job, when)
    if dry_run:
        result = _run_job_body(job, dry_run=True, http_post=http_post, when=when)
        record_cron_dry_run(job, period, detail="dry_run")
        return {
            "ok": bool(result.get("ok", True)),
            "job": job,
            "period_key": period,
            "dry_run": True,
            "skipped": False,
            "result": result,
        }
    claim = claim_cron_run(job, period)
    if not claim.get("claimed"):
        return {
            "ok": True,
            "job": job,
            "period_key": period,
            "dry_run": False,
            "skipped": True,
            "reason": claim.get("reason") or "already_ran",
        }
    run_id = int(claim["run_id"])
    try:
        result = _run_job_body(job, dry_run=False, http_post=http_post, when=when)
    except Exception as exc:
        finish_cron_run(run_id, status="error", detail=str(exc)[:240])
        return {
            "ok": False,
            "job": job,
            "period_key": period,
            "dry_run": False,
            "error": str(exc)[:240],
        }
    ok = bool(result.get("ok", True))
    finish_cron_run(
        run_id,
        status="ok" if ok else "error",
        detail=None if ok else str(result.get("error") or "job_failed")[:240],
    )
    return {
        "ok": ok,
        "job": job,
        "period_key": period,
        "dry_run": False,
        "skipped": False,
        "result": result,
    }


def run_due_jobs(*, dry_run: bool = False, http_post=None, when: datetime | None = None) -> dict[str, Any]:
    jobs = due_jobs(when)
    results = {job: run_job(job, dry_run=dry_run, http_post=http_post, when=when) for job in jobs}
    failed = any(not row.get("ok") for row in results.values())
    return {"ok": not failed, "due": jobs, "dry_run": dry_run, "results": results}


def cron_status() -> dict[str, Any]:
    last = {job: last_cron_run(job) for job in JOBS}
    return {"jobs": last, "recent": list_cron_runs(12)}
