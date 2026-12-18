from dataclasses import dataclass

from bots.freelance_bot.filters.PhraseFilter import PhraseFilter
from bots.freelance_bot.models.ProjectCard import ProjectCard


@dataclass
class TitleFilter(PhraseFilter):
    """Match phrases against the project title."""

    def field_text(self, project: ProjectCard) -> str:
        return project.title
