from dataclasses import dataclass

from bots.freelance_bot.filters.PhraseFilter import PhraseFilter
from bots.freelance_bot.models.ProjectCard import ProjectCard


@dataclass
class DescriptionFilter(PhraseFilter):
    """Match phrases against the project excerpt / description."""

    def field_text(self, project: ProjectCard) -> str:
        return project.excerpt
