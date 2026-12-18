from dataclasses import dataclass, field
from typing import Any

from bots.freelance_bot.models.ProjectCard import ProjectCard


def _obj(raw: Any) -> dict[str, Any]:
    return raw if isinstance(raw, dict) else {}


def _str(raw: Any) -> str:
    return str(raw or "").strip()


def _int(raw: Any, default: int = 0) -> int:
    try:
        return int(raw)
    except (TypeError, ValueError):
        return default


def _bool(raw: Any) -> bool:
    return bool(raw)


@dataclass
class NamedEntity:
    id: int
    name: str = ""

    @classmethod
    def from_dict(cls, raw: Any) -> "NamedEntity | None":
        data = _obj(raw)
        if "id" not in data:
            return None
        return cls(id=_int(data.get("id")), name=_str(data.get("name")))


@dataclass
class AvatarImage:
    url: str = ""
    width: int = 0
    height: int = 0

    @classmethod
    def from_dict(cls, raw: Any) -> "AvatarImage":
        data = _obj(raw)
        return cls(
            url=_str(data.get("url")),
            width=_int(data.get("width")),
            height=_int(data.get("height")),
        )


@dataclass
class ProjectAvatar:
    small: AvatarImage = field(default_factory=AvatarImage)
    large: AvatarImage = field(default_factory=AvatarImage)

    @classmethod
    def from_dict(cls, raw: Any) -> "ProjectAvatar":
        data = _obj(raw)
        return cls(
            small=AvatarImage.from_dict(data.get("small")),
            large=AvatarImage.from_dict(data.get("large")),
        )


@dataclass
class ProjectPlace:
    country: NamedEntity | None = None
    city: NamedEntity | None = None

    @classmethod
    def from_dict(cls, raw: Any) -> "ProjectPlace | None":
        if raw is None or not isinstance(raw, dict):
            return None
        return cls(
            country=NamedEntity.from_dict(raw.get("country")),
            city=NamedEntity.from_dict(raw.get("city")),
        )


@dataclass
class ProjectBudget:
    amount: int = 0
    currency: str = ""

    @classmethod
    def from_dict(cls, raw: Any) -> "ProjectBudget | None":
        if raw is None or not isinstance(raw, dict):
            return None
        if raw.get("amount") is None:
            return None
        return cls(amount=_int(raw.get("amount")), currency=_str(raw.get("currency")))

    def formatted(self) -> str:
        return f"{self.amount} {self.currency}".strip()


@dataclass
class ProjectProfile:
    id: int
    type: str = ""
    login: str = ""
    first_name: str = ""
    last_name: str = ""
    avatar: ProjectAvatar = field(default_factory=ProjectAvatar)
    self: str = ""
    rating: int | None = None
    completed_projects: int | None = None
    positive_reviews: int | None = None
    negative_reviews: int | None = None
    average_grade: float | None = None

    @classmethod
    def from_dict(cls, raw: Any) -> "ProjectProfile | None":
        if raw is None or not isinstance(raw, dict):
            return None
        if "id" not in raw:
            return None
        grade = raw.get("average_grade")
        try:
            average_grade = float(grade) if grade is not None else None
        except (TypeError, ValueError):
            average_grade = None
        return cls(
            id=_int(raw.get("id")),
            type=_str(raw.get("type")),
            login=_str(raw.get("login")),
            first_name=_str(raw.get("first_name")),
            last_name=_str(raw.get("last_name")),
            avatar=ProjectAvatar.from_dict(raw.get("avatar")),
            self=_str(raw.get("self")),
            rating=_int(raw["rating"]) if raw.get("rating") is not None else None,
            completed_projects=(
                _int(raw["completed_projects"])
                if raw.get("completed_projects") is not None
                else None
            ),
            positive_reviews=(
                _int(raw["positive_reviews"])
                if raw.get("positive_reviews") is not None
                else None
            ),
            negative_reviews=(
                _int(raw["negative_reviews"])
                if raw.get("negative_reviews") is not None
                else None
            ),
            average_grade=average_grade,
        )


@dataclass
class ProjectSelfLink:
    api: str = ""
    web: str = ""

    @classmethod
    def from_dict(cls, raw: Any) -> "ProjectSelfLink":
        if isinstance(raw, str):
            return cls(api=_str(raw), web="")
        data = _obj(raw)
        return cls(api=_str(data.get("api")), web=_str(data.get("web")))


@dataclass
class ProjectResourceLinks:
    self: ProjectSelfLink = field(default_factory=ProjectSelfLink)
    comments: str = ""
    bids: str = ""

    @classmethod
    def from_dict(cls, raw: Any) -> "ProjectResourceLinks":
        data = _obj(raw)
        return cls(
            self=ProjectSelfLink.from_dict(data.get("self")),
            comments=_str(data.get("comments")),
            bids=_str(data.get("bids")),
        )


@dataclass
class ProjectAttributes:
    name: str = ""
    description: str = ""
    description_html: str = ""
    skills: tuple[NamedEntity, ...] = ()
    status: NamedEntity | None = None
    budget: ProjectBudget | None = None
    bid_count: int = 0
    is_remote_job: bool = False
    is_premium: bool = False
    is_only_for_plus: bool = False
    location: ProjectPlace | None = None
    safe_type: str = ""
    is_personal: bool | None = None
    employer: ProjectProfile | None = None
    freelancer: ProjectProfile | None = None
    tags: tuple[NamedEntity, ...] = ()
    updates: tuple[dict[str, Any], ...] = ()
    published_at: str = ""
    expired_at: str = ""

    @classmethod
    def from_dict(cls, raw: Any) -> "ProjectAttributes":
        data = _obj(raw)
        personal = data.get("is_personal")
        return cls(
            name=_str(data.get("name")),
            description=_str(data.get("description")),
            description_html=_str(data.get("description_html")),
            skills=cls._named_tuple(data.get("skills")),
            status=NamedEntity.from_dict(data.get("status")),
            budget=ProjectBudget.from_dict(data.get("budget")),
            bid_count=_int(data.get("bid_count")),
            is_remote_job=_bool(data.get("is_remote_job")),
            is_premium=_bool(data.get("is_premium")),
            is_only_for_plus=_bool(data.get("is_only_for_plus")),
            location=ProjectPlace.from_dict(data.get("location")),
            safe_type=_str(data.get("safe_type")),
            is_personal=None if personal is None else _bool(personal),
            employer=ProjectProfile.from_dict(data.get("employer")),
            freelancer=ProjectProfile.from_dict(data.get("freelancer")),
            tags=cls._named_tuple(data.get("tags")),
            updates=tuple(item for item in data.get("updates") or [] if isinstance(item, dict)),
            published_at=_str(data.get("published_at")),
            expired_at=_str(data.get("expired_at")),
        )

    @staticmethod
    def _named_tuple(raw: Any) -> tuple[NamedEntity, ...]:
        if not isinstance(raw, list):
            return ()
        items: list[NamedEntity] = []
        for item in raw:
            entity = NamedEntity.from_dict(item)
            if entity is not None:
                items.append(entity)
        return tuple(items)

    def skill_names(self) -> tuple[str, ...]:
        names: list[str] = []
        seen: set[str] = set()
        for skill in self.skills:
            name = skill.name.strip()
            lowered = name.lower()
            if not name or lowered in seen:
                continue
            seen.add(lowered)
            names.append(name)
        return tuple(names)


@dataclass
class ProjectResource:
    """One JSON:API project — same shape in list `data[]` and details `data`."""

    id: int
    type: str = "project"
    attributes: ProjectAttributes = field(default_factory=ProjectAttributes)
    links: ProjectResourceLinks = field(default_factory=ProjectResourceLinks)

    @classmethod
    def from_dict(cls, raw: Any) -> "ProjectResource | None":
        data = _obj(raw)
        if "id" not in data:
            return None
        return cls(
            id=_int(data.get("id")),
            type=_str(data.get("type")) or "project",
            attributes=ProjectAttributes.from_dict(data.get("attributes")),
            links=ProjectResourceLinks.from_dict(data.get("links")),
        )

    def to_card(self) -> ProjectCard | None:
        title = self.attributes.name.strip()
        url = self.links.self.web.strip()
        if not title or not url:
            return None
        budget_obj = self.attributes.budget
        budget = budget_obj.formatted() if budget_obj else ""
        return ProjectCard(
            project_id=self.id,
            title=title,
            url=url,
            excerpt=self.attributes.description.strip(),
            published_at=self.attributes.published_at,
            budget=budget,
            budget_amount=budget_obj.amount if budget_obj else 0,
            budget_currency=budget_obj.currency if budget_obj else "",
            bid_count=self.attributes.bid_count,
            categories=self.attributes.skill_names(),
            skill_ids=tuple(skill.id for skill in self.attributes.skills),
            is_remote_job=self.attributes.is_remote_job,
            is_premium=self.attributes.is_premium,
            is_personal=self.attributes.is_personal,
        )


@dataclass
class ApiDocumentLinks:
    self: str = ""
    next: str = ""
    last: str = ""
    prev: str = ""
    first: str = ""

    @classmethod
    def from_dict(cls, raw: Any) -> "ApiDocumentLinks":
        data = _obj(raw)
        return cls(
            self=_str(data.get("self")),
            next=_str(data.get("next")),
            last=_str(data.get("last")),
            prev=_str(data.get("prev")),
            first=_str(data.get("first")),
        )


@dataclass
class ProjectsList:
    """GET /v2/projects — collection envelope."""

    data: tuple[ProjectResource, ...] = ()
    links: ApiDocumentLinks = field(default_factory=ApiDocumentLinks)

    @classmethod
    def from_dict(cls, raw: Any) -> "ProjectsList":
        payload = _obj(raw)
        items: list[ProjectResource] = []
        for item in payload.get("data") or []:
            resource = ProjectResource.from_dict(item)
            if resource is not None:
                items.append(resource)
        return cls(
            data=tuple(items),
            links=ApiDocumentLinks.from_dict(payload.get("links")),
        )


@dataclass
class ProjectDetails:
    """GET /v2/projects/{id} — single-entity envelope."""

    data: ProjectResource | None = None
    links: ApiDocumentLinks = field(default_factory=ApiDocumentLinks)

    @classmethod
    def from_dict(cls, raw: Any) -> "ProjectDetails":
        payload = _obj(raw)
        return cls(
            data=ProjectResource.from_dict(payload.get("data")),
            links=ApiDocumentLinks.from_dict(payload.get("links")),
        )
