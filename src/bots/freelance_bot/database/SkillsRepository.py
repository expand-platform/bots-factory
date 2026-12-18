from dataclasses import dataclass

from pymongo import ASCENDING

from bot_engine.database.BaseRepository import BaseRepository
from bots.freelance_bot.filters.WatchedCategory import WATCHED_CATEGORIES
from bots.freelance_bot.models.SkillResource import SkillsList
from bots.freelance_bot.models.StoredSkill import SKILL, StoredSkill, StoredSkillGroup


@dataclass
class SkillsRepository(BaseRepository):
    """Collection `skills` — full FreelanceHunt catalog plus watch flags."""

    collection: str = "skills"

    def setup_collections(self) -> None:
        self.ensure_index(
            self.collection,
            [(SKILL.id, ASCENDING)],
            unique=True,
            name="skill_id_unique",
        )
        self.ensure_index(
            self.collection,
            [(SKILL.category_id, ASCENDING)],
            name="skill_category_id",
        )

    def is_empty(self) -> bool:
        return self.get_collection().count_documents({}) == 0

    def sync_catalog(self, listing: SkillsList) -> int:
        """Upsert API skills. Preserves is_watched / is_selected. Returns upserted count."""
        was_empty = self.is_empty()
        incoming_ids: list[int] = []

        for skill in listing.data:
            group = skill.group
            if group is None or skill.id <= 0:
                continue
            incoming_ids.append(skill.id)
            self.update_one(
                self.collection,
                {SKILL.id: skill.id},
                {
                    "$set": {
                        SKILL.id: skill.id,
                        SKILL.name: skill.name,
                        SKILL.category_id: group.id,
                        SKILL.category_name: group.name,
                    },
                    "$setOnInsert": {
                        SKILL.is_watched: False,
                        SKILL.is_selected: False,
                    },
                },
                upsert=True,
            )

        if incoming_ids:
            self.delete_many(
                self.collection,
                {SKILL.id: {"$nin": incoming_ids}},
            )

        if was_empty:
            self.apply_seed()

        return len(incoming_ids)

    def seed_from_watched_categories(self) -> None:
        """Fallback catalog when API is unavailable and the collection is empty."""
        for category in WATCHED_CATEGORIES:
            for skill in category.skills:
                self.update_one(
                    self.collection,
                    {SKILL.id: skill.id},
                    {
                        "$set": {
                            SKILL.id: skill.id,
                            SKILL.name: skill.name,
                            SKILL.category_id: category.id,
                            SKILL.category_name: category.name,
                            SKILL.is_watched: True,
                            SKILL.is_selected: True,
                        }
                    },
                    upsert=True,
                )

    def apply_seed(self) -> None:
        """Mark hardcoded watched groups as selected after the first API sync."""
        watched_ids = {
            skill.id for category in WATCHED_CATEGORIES for skill in category.skills
        }
        group_ids = {category.id for category in WATCHED_CATEGORIES}
        for group_id in group_ids:
            self.update_many(
                self.collection,
                {SKILL.category_id: group_id},
                {"$set": {SKILL.is_selected: True, SKILL.is_watched: True}},
            )
        for skill_id in watched_ids:
            self.update_one(
                self.collection,
                {SKILL.id: skill_id},
                {"$set": {SKILL.is_watched: True, SKILL.is_selected: True}},
            )

    def list_all(self) -> tuple[StoredSkill, ...]:
        documents = self.find(self.collection)
        skills = [self._from_document(document) for document in documents]
        skills.sort(key=lambda item: (item.category_name.lower(), item.name.lower()))
        return tuple(skills)

    def list_grouped(self) -> tuple[StoredSkillGroup, ...]:
        buckets: dict[int, list[StoredSkill]] = {}
        names: dict[int, str] = {}
        selected: dict[int, bool] = {}
        for skill in self.list_all():
            names[skill.category_id] = skill.category_name
            selected[skill.category_id] = skill.is_selected
            buckets.setdefault(skill.category_id, []).append(skill)

        groups: list[StoredSkillGroup] = []
        for category_id, skills in buckets.items():
            groups.append(
                StoredSkillGroup(
                    id=category_id,
                    name=names[category_id],
                    is_selected=selected[category_id],
                    skills=tuple(skills),
                )
            )
        groups.sort(key=lambda item: item.name.lower())
        return tuple(groups)

    def watched_skill_ids(self) -> frozenset[int]:
        documents = self.find(self.collection, {SKILL.is_watched: True})
        return frozenset(int(document[SKILL.id]) for document in documents)

    def watched_skill_names(self) -> frozenset[str]:
        documents = self.find(self.collection, {SKILL.is_watched: True})
        return frozenset(
            str(document.get(SKILL.name, "")).lower() for document in documents
        )

    def resolve_name(self, name: str) -> StoredSkillGroup | StoredSkill | None:
        lowered = name.lower()
        groups = self.list_grouped()
        for group in groups:
            if group.name.lower() == lowered:
                return group
        for group in groups:
            for skill in group.skills:
                if skill.name.lower() == lowered:
                    return skill
        return None

    def select_group(self, category_id: int) -> None:
        self.update_many(
            self.collection,
            {SKILL.category_id: category_id},
            {"$set": {SKILL.is_selected: True, SKILL.is_watched: True}},
        )

    def unselect_group(self, category_id: int) -> None:
        self.update_many(
            self.collection,
            {SKILL.category_id: category_id},
            {"$set": {SKILL.is_selected: False, SKILL.is_watched: False}},
        )

    def watch_skill(self, skill_id: int) -> None:
        skill = self._from_document(
            self.find_one(self.collection, {SKILL.id: skill_id}) or {}
        )
        if skill.id <= 0:
            return
        self.update_many(
            self.collection,
            {SKILL.category_id: skill.category_id},
            {"$set": {SKILL.is_selected: True}},
        )
        self.update_one(
            self.collection,
            {SKILL.id: skill_id},
            {"$set": {SKILL.is_watched: True, SKILL.is_selected: True}},
        )

    def unwatch_skill(self, skill_id: int) -> None:
        self.update_one(
            self.collection,
            {SKILL.id: skill_id},
            {"$set": {SKILL.is_watched: False}},
        )

    @staticmethod
    def _from_document(document: dict) -> StoredSkill:
        return StoredSkill(
            id=int(document.get(SKILL.id, 0) or 0),
            name=str(document.get(SKILL.name, "")),
            category_id=int(document.get(SKILL.category_id, 0) or 0),
            category_name=str(document.get(SKILL.category_name, "")),
            is_watched=bool(document.get(SKILL.is_watched, False)),
            is_selected=bool(document.get(SKILL.is_selected, False)),
        )
