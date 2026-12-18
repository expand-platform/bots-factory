from dataclasses import dataclass

from bots.freelance_bot.database.SkillsRepository import SkillsRepository
from bots.freelance_bot.models.ProjectCard import ProjectCard


@dataclass
class CategoryFilter:
    """Allow-list of watched skill ids from MongoDB."""

    skills_repo: SkillsRepository

    def matches(self, project: ProjectCard) -> bool:
        allowed_ids = self.skills_repo.watched_skill_ids()
        if not allowed_ids:
            return False

        if project.skill_ids:
            return any(skill_id in allowed_ids for skill_id in project.skill_ids)

        if not project.categories:
            return False
        allowed_names = self.skills_repo.watched_skill_names()
        return any(label.lower() in allowed_names for label in project.categories)
