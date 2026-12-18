from dataclasses import dataclass, field

from bot_engine.app.BaseApp import BaseApp
from bot_engine.handlers.Handlers import Handlers

from bots.freelance_bot.api.FreelanceHuntApi import FreelanceHuntApi
from bots.freelance_bot.database.ProjectsRepository import ProjectsRepository
from bots.freelance_bot.database.SettingsRepository import SettingsRepository
from bots.freelance_bot.database.SkillsRepository import SkillsRepository
from bots.freelance_bot.config.Settings import PROJECTS_CLEANUP_HOUR
from bots.freelance_bot.filters.CategoryFilter import CategoryFilter
from bots.freelance_bot.scheduler.BotScheduler import BotScheduler
from bots.freelance_bot.projects.ProjectPicker import ProjectPicker
from bots.freelance_bot.projects.TelegramNotifier import TelegramNotifier
from bots.freelance_bot.projects.TodayReport import TodayReportBuilder
from bots.freelance_bot.scanner.ProjectFeed import ProjectFeed
from bots.freelance_bot.scanner.Scanner import Scanner
from bots.freelance_bot.scanner.ScanManager import ScanManager


@dataclass
class App(BaseApp):
    api: FreelanceHuntApi = field(init=False)
    projects_repo: ProjectsRepository = field(init=False)
    settings_repo: SettingsRepository = field(init=False)
    skills_repo: SkillsRepository = field(init=False)
    scan_manager: ScanManager = field(init=False)
    today_report_builder: TodayReportBuilder = field(init=False)
    notifier: TelegramNotifier = field(init=False)

    def set_database(self) -> None:
        self.db.cache_users()

    def set_repositories(self) -> None:
        self.projects_repo = ProjectsRepository(database=self.db)
        self.settings_repo = SettingsRepository(database=self.db)
        self.skills_repo = SkillsRepository(database=self.db)

    def set_extra_settings(self) -> None:
        self._sync_skills_catalog()
        self.notifier = TelegramNotifier(bot=self.bot, languages=self.languages)
        category_filter = CategoryFilter(skills_repo=self.skills_repo)
        picker = ProjectPicker(category_filter=category_filter)
        feed = ProjectFeed(api=self.api)
        scanner = Scanner(
            feed=feed,
            projects_repo=self.projects_repo,
            settings_repo=self.settings_repo,
            notifier=self.notifier,
            picker=picker,
        )
        self.scan_manager = ScanManager(
            scanner=scanner,
            settings_repo=self.settings_repo,
        )
        self.today_report_builder = TodayReportBuilder(
            feed=feed,
            settings_repo=self.settings_repo,
            picker=picker,
        )

    def _sync_skills_catalog(self) -> None:
        try:
            listing = self.api.fetch_skills()
            count = self.skills_repo.sync_catalog(listing)
            print(f"📂 Skills catalog synced: {count} items")
        except Exception as error:
            print(f"🔴 Skills catalog sync failed: {error}")

        if not self.skills_repo.watched_skill_ids():
            self.skills_repo.seed_from_watched_categories()
            print("📂 Skills catalog seeded from WatchedCategory fallback")

    def set_handlers(self, handlers: Handlers) -> None:
        handlers.set_handlers()
        print("🟢 Bot handlers set!")

    def set_scheduler(self, scheduler: BotScheduler) -> None:
        settings = self.settings_repo.get()

        scheduler.add_cron_job(
            self._cleanup_seen_projects,
            job_id=BotScheduler.PROJECTS_CLEANUP_JOB_ID,
            hour=PROJECTS_CLEANUP_HOUR,
            minute=0,
        )
        if settings.scan_enabled:
            scheduler.add_interval_job(
                self.scan_manager.run,
                job_id=BotScheduler.INTERVAL_SCAN_JOB_ID,
                minutes=settings.poll_interval_minutes,
            )
        scheduler.start()
        self.scheduler = scheduler

    def _cleanup_seen_projects(self) -> None:
        deleted = self.projects_repo.clear()
        print(f"🧹 Seen projects cleared: {deleted}")

    def run_server(self) -> None:
        self.server.run()
