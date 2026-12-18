from dataclasses import dataclass, field

from bots.freelance_bot.config.Settings import TODAY_REPORT
from bots.freelance_bot.database.SettingsRepository import SettingsRepository
from bots.freelance_bot.filters.BidCountFilter import BidCountFilter
from bots.freelance_bot.filters.BudgetFilter import BudgetFilter
from bots.freelance_bot.models.ProjectCard import ProjectCard
from bots.freelance_bot.projects.ProjectPicker import ProjectPicker
from bots.freelance_bot.scanner.ProjectFeed import ProjectFeed


@dataclass(frozen=True)
class TodayReport:
    """Snapshot of today's profile matches. Does not mark projects seen."""

    profile_count: int
    profile: tuple[ProjectCard, ...]
    low_bid: tuple[ProjectCard, ...]
    high_budget: tuple[ProjectCard, ...]


@dataclass
class TodayReportBuilder:
    """Today feed → picker profile → low-bid and high-budget slices."""

    feed: ProjectFeed
    settings_repo: SettingsRepository
    picker: ProjectPicker
    bid_count_filter: BidCountFilter = field(default_factory=BidCountFilter)
    budget_filter: BudgetFilter = field(default_factory=BudgetFilter)

    def build(self) -> TodayReport:
        settings = self.settings_repo.get()
        profile: list[ProjectCard] = []
        for card in self.feed.iter_today():
            if not self.picker.matches_profile(card, settings):
                continue
            profile.append(card)

        low_bid = tuple(
            sorted(
                (
                    card
                    for card in profile
                    if self.bid_count_filter.matches(card, TODAY_REPORT.max_bid_count)
                ),
                key=lambda card: (card.bid_count, card.project_id),
            )[: TODAY_REPORT.list_cap]
        )
        high_budget = tuple(
            sorted(
                (
                    card
                    for card in profile
                    if self.budget_filter.matches(
                        card,
                        min_amount=TODAY_REPORT.min_budget_amount,
                        currency=TODAY_REPORT.budget_currency,
                    )
                ),
                key=lambda card: (-card.budget_amount, card.project_id),
            )[: TODAY_REPORT.list_cap]
        )
        return TodayReport(
            profile_count=len(profile),
            profile=tuple(profile[: TODAY_REPORT.profile_cap]),
            low_bid=low_bid,
            high_budget=high_budget,
        )
