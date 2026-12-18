from dataclasses import dataclass, field

from bots.freelance_bot.config.Settings import USE_TITLE_FILTER, BotSettings
from bots.freelance_bot.filters.BidCountFilter import BidCountFilter
from bots.freelance_bot.filters.CategoryFilter import CategoryFilter
from bots.freelance_bot.filters.ProjectFlagsFilter import ProjectFlagsFilter
from bots.freelance_bot.filters.TitleFilter import TitleFilter
from bots.freelance_bot.models.ProjectCard import ProjectCard
from bots.freelance_bot.projects.ProjectScorer import ProjectScorer


@dataclass
class ProjectPicker:
    """Отбор: CategoryFilter → bid/flags → TitleFilter → (позже DescriptionFilter / ProjectScorer)."""

    category_filter: CategoryFilter
    title_filter: TitleFilter = field(default_factory=TitleFilter)
    bid_count_filter: BidCountFilter = field(default_factory=BidCountFilter)
    flags_filter: ProjectFlagsFilter = field(default_factory=ProjectFlagsFilter)
    scorer: ProjectScorer = field(default_factory=ProjectScorer)

    def matches_profile(
        self,
        project: ProjectCard,
        settings: BotSettings,
    ) -> bool:
        if not self.category_filter.matches(project):
            return False
        return self.flags_filter.matches(project, settings)

    def pick(
        self,
        project: ProjectCard,
        settings: BotSettings,
    ) -> bool:
        if not self.matches_profile(project, settings):
            return False
        if not self.bid_count_filter.matches(project, settings.max_bid_count):
            return False
        if USE_TITLE_FILTER and not self.title_filter.matches(project, settings.keywords):
            return False
        return True
