from dataclasses import dataclass

from bots.freelance_bot.models.ProjectCard import ProjectCard


@dataclass
class PhraseFilter:
    """Allow if any phrase is a substring of the chosen project field."""

    def field_text(self, project: ProjectCard) -> str:
        raise NotImplementedError

    def expand_for_matching(self, phrases: tuple[str, ...]) -> tuple[str, ...]:
        """Add a lowercase variant of each phrase (Notion → notion) before search."""
        expanded: list[str] = []
        seen: set[str] = set()

        for phrase in phrases:
            for variant in (phrase, phrase.lower()):
                if variant in seen:
                    continue
                seen.add(variant)
                expanded.append(variant)

        return tuple(expanded)

    def matches(self, project: ProjectCard, phrases: tuple[str, ...]) -> bool:
        if not phrases:
            return True

        text = self.field_text(project).lower()
        search_terms = self.expand_for_matching(phrases)
        return any(term.lower() in text for term in search_terms)
