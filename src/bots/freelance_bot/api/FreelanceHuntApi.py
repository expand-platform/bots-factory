from dataclasses import dataclass
from typing import Any

from bot_engine.api.ApiClients import BaseApiClient
from bots.freelance_bot.models.ProjectCard import ProjectCard
from bots.freelance_bot.models.ProjectResource import ProjectDetails, ProjectsList
from bots.freelance_bot.models.SkillResource import SkillGroup, SkillResource, SkillsList

BASE_URL = "https://api.freelancehunt.com/v2"
PROJECTS_PATH = "/projects"
SKILLS_PATH = "/skills"


@dataclass
class FreelanceHuntApi(BaseApiClient):
    """FreelanceHunt API 2.0 — projects list and project details."""

    base_url: str = BASE_URL

    def list_projects(
        self,
        *,
        page: int = 1,
        filters: dict[str, Any] | None = None,
    ) -> ProjectsList:
        """GET /v2/projects — open projects page."""
        params: dict[str, Any] = {}
        if page > 1:
            params["page[number]"] = page
        if filters:
            for name, value in filters.items():
                if value is None or value == "":
                    continue
                params[f"filter[{name}]"] = value
        payload = self.get(PROJECTS_PATH, params=params or None)
        return ProjectsList.from_dict(payload)

    def get_project(self, project_id: int) -> ProjectDetails:
        """GET /v2/projects/{id} — project details."""
        payload = self.get(f"{PROJECTS_PATH}/{project_id}")
        return ProjectDetails.from_dict(payload)

    def list_skills(self, *, page: int = 1) -> SkillsList:
        """GET /v2/skills — one page of skills."""
        params: dict[str, Any] | None = None
        if page > 1:
            params = {"page[number]": page}
        payload = self.get(SKILLS_PATH, params=params)
        return SkillsList.from_dict(payload)

    def fetch_skills(self) -> SkillsList:
        """All skill pages (currently ~121 items, usually one page)."""
        items: list[SkillResource] = []
        page = 1
        listing = SkillsList()
        while True:
            listing = self.list_skills(page=page)
            items.extend(listing.data)
            if not listing.links.next:
                break
            page += 1
        return SkillsList(data=tuple(items), links=listing.links)

    def list_skill_groups(self) -> tuple[SkillGroup, ...]:
        """Skill groups (big categories) with nested skills (subcategories)."""
        return self.fetch_skills().grouped()

    def fetch_projects(self, pages: int) -> list[ProjectCard]:
        cards: list[ProjectCard] = []
        seen_ids: set[int] = set()

        for page in range(1, max(pages, 1) + 1):
            listing = self.list_projects(page=page)
            for resource in listing.data:
                card = resource.to_card()
                if card is None or card.project_id in seen_ids:
                    continue
                seen_ids.add(card.project_id)
                cards.append(card)

            if not listing.links.next:
                break

        return cards

    def fetch_project(self, project_id: int) -> ProjectCard | None:
        details = self.get_project(project_id)
        if details.data is None:
            return None
        return details.data.to_card()
