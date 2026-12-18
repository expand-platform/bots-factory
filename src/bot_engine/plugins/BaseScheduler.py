from abc import ABC
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from apscheduler.jobstores.base import JobLookupError
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from bot_engine.bot.Bot import BaseBot
from bot_engine.config.BotConfig import BaseBotConfig
from bot_engine.utils.DateTimeZones import DateTimeZones


@dataclass(frozen=True)
class ScheduledJob:
    """Readonly snapshot of an APScheduler job for bot UI."""

    job_id: str
    next_run_time: datetime | None
    trigger_description: str


@dataclass
class BaseScheduler(ABC):
    """
    APScheduler wrapper for bot background jobs.

    Register tasks in either way:
    1. Before start(): scheduler.add_interval_job(func, ...) from main or BotPlugins
    2. Override register_jobs() in a bot-specific subclass (template method)

    start() calls register_jobs(), then applies queued jobs, then runs APScheduler.
    After start(), add_* applies immediately (replace_existing).
    """

    bot: BaseBot
    config: BaseBotConfig

    _apscheduler: BackgroundScheduler = field(init=False)
    _pending_jobs: list[dict[str, Any]] = field(init=False)

    def __post_init__(self) -> None:
        self._apscheduler = BackgroundScheduler(timezone=self._scheduler_timezone())
        self._pending_jobs = []

    def _scheduler_timezone(self) -> ZoneInfo:
        """Wall-clock timezone for cron hours and next_run display. Default Europe/Kyiv."""
        return DateTimeZones.EUROPE_KYIV

    def register_jobs(self) -> None:
        """Override to register bot-specific jobs via add_* helpers."""

    def add_interval_job(
        self,
        func: Callable,
        *,
        job_id: str,
        minutes: int = 0,
        hours: int = 0,
        seconds: int = 0,
        **job_kwargs: Any,
    ) -> "BaseScheduler":
        """Queue an interval job, or add it immediately if the scheduler is running."""
        spec = {
            "func": func,
            "trigger": "interval",
            "trigger_kwargs": {
                "minutes": minutes,
                "hours": hours,
                "seconds": seconds,
            },
            "job_id": job_id,
            "job_kwargs": {
                "replace_existing": True,
                **job_kwargs,
            },
        }
        return self._queue_or_apply(spec)

    def add_cron_job(
        self,
        func: Callable,
        *,
        job_id: str,
        trigger: CronTrigger | None = None,
        **cron_kwargs: Any,
    ) -> "BaseScheduler":
        """Queue a cron job, or add it immediately if the scheduler is running."""
        if trigger is None:
            cron_kwargs.setdefault("timezone", self._scheduler_timezone())
        spec = {
            "func": func,
            "trigger": trigger or CronTrigger(**cron_kwargs),
            "trigger_kwargs": {},
            "job_id": job_id,
            "job_kwargs": {
                "replace_existing": True,
            },
        }
        return self._queue_or_apply(spec)

    def _queue_or_apply(self, spec: dict[str, Any]) -> "BaseScheduler":
        if self._apscheduler.running:
            self._apply_job(spec)
            print(f"🗓 Registered job {spec['job_id']}")
            return self
        self._pending_jobs.append(spec)
        return self

    def _apply_job(self, job: dict[str, Any]) -> None:
        trigger = job["trigger"]
        trigger_kwargs = job["trigger_kwargs"]

        if isinstance(trigger, str):
            self._apscheduler.add_job(
                job["func"],
                trigger=trigger,
                id=job["job_id"],
                **trigger_kwargs,
                **job["job_kwargs"],
            )
            return

        self._apscheduler.add_job(
            job["func"],
            trigger=trigger,
            id=job["job_id"],
            **job["job_kwargs"],
        )

    def _apply_pending_jobs(self) -> None:
        for job in self._pending_jobs:
            self._apply_job(job)

        if self._pending_jobs:
            print(f"🗓 Registered {len(self._pending_jobs)} scheduler job(s)")
        self._pending_jobs.clear()

    def start(self) -> None:
        self.register_jobs()
        self._apply_pending_jobs()
        if not self._apscheduler.running:
            self._apscheduler.start()
        print(f"🟢 Scheduler started: {self.__class__.__name__} ({self._scheduler_timezone()})")

    def stop(self) -> None:
        if self._apscheduler.running:
            self._apscheduler.shutdown(wait=False)
            print(f"⏹ Scheduler stopped: {self.__class__.__name__}")

    def list_jobs(self) -> tuple[ScheduledJob, ...]:
        jobs = [
            ScheduledJob(
                job_id=job.id,
                next_run_time=self._aware(job.next_run_time),
                trigger_description=str(job.trigger),
            )
            for job in self._apscheduler.get_jobs()
        ]
        return tuple(sorted(jobs, key=lambda item: item.job_id))

    def _aware(self, when: datetime | None) -> datetime | None:
        if when is None:
            return None
        return DateTimeZones.to_local(when, timezone=self._scheduler_timezone())

    def has_job(self, job_id: str) -> bool:
        return self._apscheduler.get_job(job_id) is not None

    def remove_job(self, job_id: str) -> bool:
        try:
            self._apscheduler.remove_job(job_id)
        except JobLookupError:
            return False
        print(f"🗓 Removed job {job_id}")
        return True

    def reschedule_interval_job(
        self,
        job_id: str,
        *,
        minutes: int = 0,
        hours: int = 0,
        seconds: int = 0,
    ) -> None:
        """Update interval of a running job (e.g. after settings change in bot)."""
        if not self._apscheduler.running:
            return
        if self._apscheduler.get_job(job_id) is None:
            return

        self._apscheduler.reschedule_job(
            job_id,
            trigger="interval",
            minutes=minutes,
            hours=hours,
            seconds=seconds,
        )
        print(f"🗓 Rescheduled job {job_id}: every {minutes} min")
