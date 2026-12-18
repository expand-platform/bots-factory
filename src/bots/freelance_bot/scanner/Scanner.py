from dataclasses import dataclass

from bot_engine.api.ApiClients import ApiError
from bots.freelance_bot.database.ProjectsRepository import ProjectsRepository
from bots.freelance_bot.database.SettingsRepository import SettingsRepository
from bots.freelance_bot.projects.ProjectPicker import ProjectPicker
from bots.freelance_bot.projects.TelegramNotifier import TelegramNotifier
from bots.freelance_bot.scanner.ProjectFeed import ProjectFeed


@dataclass
class Scanner:
    """
    Today feed → CategoryFilter → bid/flags → TitleFilter → notify → mark_seen.

    Stops pagination on the first project older than today (Europe/Kyiv).
    In Mongo only projects we already sent. Scoring is not wired yet.
    """

    feed: ProjectFeed
    projects_repo: ProjectsRepository
    settings_repo: SettingsRepository
    notifier: TelegramNotifier
    picker: ProjectPicker

    def scan(self, *, manual: bool = False, chat_id: int | None = None) -> int:
        notify_chat_id = self.notifier.resolve_chat_id(manual=manual, chat_id=chat_id)
        settings = self.settings_repo.get()

        fetched_count = 0
        matched_count = 0
        sent_count = 0

        try:
            for card in self.feed.iter_today():
                fetched_count += 1
                if not self.picker.pick(card, settings):
                    continue

                matched_count += 1
                if self.projects_repo.has_project(card.project_id):
                    continue

                self.notifier.notify_about_project(notify_chat_id, card)
                self.projects_repo.mark_seen(card)
                sent_count += 1
        except ApiError as error:
            self.notifier.notify_api_error(notify_chat_id, error)
            return sent_count

        if manual and sent_count == 0:
            self.notifier.notify_no_new_projects(notify_chat_id)

        print(
            f"🔍 Scan done: fetched={fetched_count}, matched={matched_count}, "
            f"sent={sent_count}, manual={manual}"
        )
        return sent_count
