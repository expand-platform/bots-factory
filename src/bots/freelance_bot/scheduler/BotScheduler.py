from dataclasses import dataclass
from typing import ClassVar

from bot_engine.plugins.BaseScheduler import BaseScheduler
from bots.freelance_bot.database.Database import Database
from bots.freelance_bot.scheduler.JobIds import JOB_IDS


@dataclass
class BotScheduler(BaseScheduler):
    """Bot scheduler. Jobs register via add_* before start() or in register_jobs()."""

    INTERVAL_SCAN_JOB_ID: ClassVar[str] = JOB_IDS.interval_scan
    PROJECTS_CLEANUP_JOB_ID: ClassVar[str] = JOB_IDS.projects_cleanup

    database: Database
