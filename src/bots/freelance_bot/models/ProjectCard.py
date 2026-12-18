from dataclasses import dataclass


@dataclass
class ProjectCard:
    """Scan DTO. Saved to Mongo only after we notify about it."""

    project_id: int
    title: str
    url: str
    excerpt: str
    published_at: str
    budget: str = ""
    budget_amount: int = 0
    budget_currency: str = ""
    bid_count: int = 0
    categories: tuple[str, ...] = ()
    skill_ids: tuple[int, ...] = ()
    is_remote_job: bool = False
    is_premium: bool = False
    is_personal: bool | None = None


@dataclass
class ProjectDocument:
    project_id: str = "project_id"
    first_seen_at: str = "first_seen_at"
    title: str = "title"
    excerpt: str = "excerpt"
    url: str = "url"
    published_at: str = "published_at"
    budget: str = "budget"
    categories: str = "categories"


PROJECT = ProjectDocument()
