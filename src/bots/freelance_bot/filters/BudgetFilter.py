from dataclasses import dataclass

from bots.freelance_bot.models.ProjectCard import ProjectCard


@dataclass
class BudgetFilter:
    """Keep projects with budget amount strictly above the threshold in one currency."""

    def matches(
        self,
        project: ProjectCard,
        *,
        min_amount: int,
        currency: str,
    ) -> bool:
        if project.budget_amount <= min_amount:
            return False
        return project.budget_currency.upper() == currency.upper()
