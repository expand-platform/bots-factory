from dataclasses import dataclass

from bots.freelance_bot.config.Settings import BotSettings
from bots.freelance_bot.models.ProjectCard import ProjectCard


@dataclass
class ProjectFlagsFilter:
    """Keep freelance projects; drop long-term remote jobs / premium / personal."""

    def matches(self, project: ProjectCard, settings: BotSettings) -> bool:
        # settings.is_remote_job=False → фильтр вкл: оставляем проекты (API false),
        # режем долгосрочную удалёнку/офис (API true).
        if not settings.is_remote_job and project.is_remote_job:
            return False
        if settings.skip_premium and project.is_premium:
            return False
        if settings.skip_personal and bool(project.is_personal):
            return False
        return True
