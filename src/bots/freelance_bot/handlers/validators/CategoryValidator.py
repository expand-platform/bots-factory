from dataclasses import dataclass

from bot_engine.handlers.validators.CommaListValidator import CommaListValidator
from bots.freelance_bot.models.StoredSkill import StoredSkillGroup


@dataclass(frozen=True)
class CatalogIndex:
    group_index: int
    skill_index: int | None = None


@dataclass
class CategoryValidator(CommaListValidator):
    @property
    def max_categories(self) -> int:
        return self.max_items

    def parse_catalog_indexes(
        self,
        text: str,
        groups: tuple[StoredSkillGroup, ...],
    ) -> tuple[CatalogIndex, ...] | None:
        if not groups:
            return None

        indexes: list[CatalogIndex] = []
        seen: set[tuple[int, int | None]] = set()
        has_token = False

        for part in text.split(","):
            token = part.strip()
            if not token:
                continue
            has_token = True
            parsed = self._parse_one_index(token, groups)
            if parsed is None:
                return None
            key = (parsed.group_index, parsed.skill_index)
            if key in seen:
                continue
            seen.add(key)
            indexes.append(parsed)

        if not has_token:
            return None
        return tuple(indexes)

    def _parse_one_index(
        self,
        token: str,
        groups: tuple[StoredSkillGroup, ...],
    ) -> CatalogIndex | None:
        if "." in token:
            left, right = token.split(".", 1)
            if not left.isdigit() or not right.isdigit():
                return None
            group_number = int(left)
            skill_number = int(right)
            if group_number < 1 or group_number > len(groups):
                return None
            group = groups[group_number - 1]
            if skill_number < 1 or skill_number > len(group.skills):
                return None
            return CatalogIndex(
                group_index=group_number - 1,
                skill_index=skill_number - 1,
            )

        if not token.isdigit():
            return None
        group_number = int(token)
        if group_number < 1 or group_number > len(groups):
            return None
        return CatalogIndex(group_index=group_number - 1)
