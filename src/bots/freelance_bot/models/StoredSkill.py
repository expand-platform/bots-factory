from dataclasses import dataclass


@dataclass(frozen=True)
class SkillFields:
    id: str = "id"
    name: str = "name"
    category_id: str = "category_id"
    category_name: str = "category_name"
    is_watched: str = "is_watched"
    is_selected: str = "is_selected"


SKILL = SkillFields()


@dataclass(frozen=True)
class StoredSkill:
    """One FreelanceHunt skill persisted in MongoDB."""

    id: int
    name: str
    category_id: int
    category_name: str
    is_watched: bool = False
    is_selected: bool = False


@dataclass(frozen=True)
class StoredSkillGroup:
    """Skill group (category) with nested catalog skills."""

    id: int
    name: str
    is_selected: bool
    skills: tuple[StoredSkill, ...] = ()
