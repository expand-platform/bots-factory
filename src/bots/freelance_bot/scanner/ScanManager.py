from dataclasses import dataclass

from bot_engine.utils.DateTimeZones import DateTimeZones
from bots.freelance_bot.database.SettingsRepository import SettingsRepository
from bots.freelance_bot.scanner.Scanner import Scanner


@dataclass
class ScanManager:
    """
    Entry point for scheduler and /parse.

    Checks working hours, then delegates the scan cycle to Scanner.
    """

    scanner: Scanner
    settings_repo: SettingsRepository

    def run(self, *, manual: bool = False, chat_id: int | None = None) -> int:
        settings = self.settings_repo.get()
        if not manual and not settings.scan_enabled:
            print("⏸ FreelanceHunt scan skipped: scan disabled")
            return 0
        if not manual and not DateTimeZones.is_working_hours(
            start_hour=settings.work_start_hour,
            end_hour=settings.work_end_hour,
        ):
            print("⏸ FreelanceHunt scan skipped: outside working hours")
            return 0

        return self.scanner.scan(manual=manual, chat_id=chat_id)
