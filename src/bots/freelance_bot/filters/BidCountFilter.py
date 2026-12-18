from dataclasses import dataclass

from bots.freelance_bot.models.ProjectCard import ProjectCard


@dataclass
class BidCountFilter:
    """Keep projects with bid_count strictly below the configured max."""

    def matches(self, project: ProjectCard, max_bid_count: int) -> bool:
        if max_bid_count <= 0:
            return True
        return project.bid_count < max_bid_count
