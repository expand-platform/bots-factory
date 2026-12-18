from dataclasses import dataclass, field
from typing import Any

from bots.freelance_bot.models.ProjectResource import (
    ApiDocumentLinks,
    NamedEntity,
)


def _obj(raw: Any) -> dict[str, Any]:
    return raw if isinstance(raw, dict) else {}


def _str(raw: Any) -> str:
    return str(raw or "").strip()


def _int(raw: Any, default: int = 0) -> int:
    try:
        return int(raw)
    except (TypeError, ValueError):
        return default


@dataclass
class SkillAttributes:
    name: str = ""
    group: NamedEntity | None = None

    @classmethod
    def from_dict(cls, raw: Any) -> "SkillAttributes":
        data = _obj(raw)
        return cls(
            name=_str(data.get("name")),
            group=NamedEntity.from_dict(data.get("group")),
        )


@dataclass
class SkillResource:
    """One JSON:API skill from GET /v2/skills."""

    id: int
    type: str = "skill"
    attributes: SkillAttributes = field(default_factory=SkillAttributes)

    @classmethod
    def from_dict(cls, raw: Any) -> "SkillResource | None":
        data = _obj(raw)
        if "id" not in data:
            return None
        return cls(
            id=_int(data.get("id")),
            type=_str(data.get("type")) or "skill",
            attributes=SkillAttributes.from_dict(data.get("attributes")),
        )

    @property
    def name(self) -> str:
        return self.attributes.name

    @property
    def group(self) -> NamedEntity | None:
        return self.attributes.group


@dataclass
class SkillGroup:
    """Top-level skill group (category) with nested skills (subcategories)."""

    id: int
    name: str
    skills: tuple[SkillResource, ...] = ()


@dataclass
class SkillsList:
    """GET /v2/skills — collection envelope."""

    data: tuple[SkillResource, ...] = ()
    links: ApiDocumentLinks = field(default_factory=ApiDocumentLinks)

    @classmethod
    def from_dict(cls, raw: Any) -> "SkillsList":
        payload = _obj(raw)
        items: list[SkillResource] = []
        for item in payload.get("data") or []:
            resource = SkillResource.from_dict(item)
            if resource is not None:
                items.append(resource)
        return cls(
            data=tuple(items),
            links=ApiDocumentLinks.from_dict(payload.get("links")),
        )

    def grouped(self) -> tuple[SkillGroup, ...]:
        buckets: dict[int, list[SkillResource]] = {}
        names: dict[int, str] = {}
        for skill in self.data:
            group = skill.group
            if group is None:
                continue
            names[group.id] = group.name
            buckets.setdefault(group.id, []).append(skill)

        groups: list[SkillGroup] = []
        for group_id, skills in buckets.items():
            ordered = tuple(sorted(skills, key=lambda item: item.name.lower()))
            groups.append(SkillGroup(id=group_id, name=names[group_id], skills=ordered))
        groups.sort(key=lambda item: item.name.lower())
        return tuple(groups)
