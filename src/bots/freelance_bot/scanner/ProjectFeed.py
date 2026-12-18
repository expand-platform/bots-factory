from collections.abc import Iterator
from dataclasses import dataclass

from bot_engine.utils.DateTimeZones import DateTimeZones
from bots.freelance_bot.api.FreelanceHuntApi import FreelanceHuntApi
from bots.freelance_bot.config.Settings import MAX_PAGES_TO_SCAN
from bots.freelance_bot.models.ProjectCard import ProjectCard


@dataclass
class ProjectFeed:
    """GET /v2/projects pages until a project older than today (Europe/Kyiv)."""

    api: FreelanceHuntApi

    def iter_today(self) -> Iterator[ProjectCard]:
        for page in range(1, max(MAX_PAGES_TO_SCAN, 1) + 1):
            listing = self.api.list_projects(page=page)
            reached_older = False
            for resource in listing.data:
                card = resource.to_card()
                if card is None:
                    continue
                if DateTimeZones.is_today(card.published_at) is False:
                    print(f"⏹ Today cutoff: older than today (page={page})")
                    reached_older = True
                    break
                yield card
            if reached_older or not listing.links.next:
                return
