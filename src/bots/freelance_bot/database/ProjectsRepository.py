from dataclasses import dataclass
from datetime import datetime, timezone

from pymongo import ASCENDING

from bot_engine.database.BaseRepository import BaseRepository
from bots.freelance_bot.models.ProjectCard import PROJECT, ProjectCard


@dataclass
class ProjectsRepository(BaseRepository):
    """
    Collection `projects` — interesting cards we already sent to Telegram.
    """

    collection: str = "projects"

    def setup_collections(self) -> None:
        self.ensure_index(
            self.collection,
            [(PROJECT.project_id, ASCENDING)],
            unique=True,
            name="project_id_unique",
        )

    def has_project(self, project_id: int) -> bool:
        return self.find_one(self.collection, {PROJECT.project_id: project_id}) is not None

    def mark_seen(self, project: ProjectCard) -> bool:
        """Save a project we notified about. Returns True if this id was new."""
        if self.has_project(project.project_id):
            return False

        self.update_one(
            self.collection,
            {PROJECT.project_id: project.project_id},
            {
                "$setOnInsert": {
                    PROJECT.project_id: project.project_id,
                    PROJECT.first_seen_at: datetime.now(timezone.utc),
                    PROJECT.title: project.title,
                    PROJECT.excerpt: project.excerpt,
                    PROJECT.url: project.url,
                    PROJECT.published_at: project.published_at,
                    PROJECT.budget: project.budget,
                    PROJECT.categories: list(project.categories),
                }
            },
            upsert=True,
        )
        return True

    def clear(self) -> int:
        """Delete all notified projects. Returns how many documents were removed."""
        return self.delete_many(self.collection)
