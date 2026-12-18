from dataclasses import dataclass, replace

from bot_engine.database.BaseRepository import BaseRepository
from bots.freelance_bot.config.Settings import (
    DEFAULT_SETTINGS,
    SETTINGS,
    SETTINGS_COLLECTION,
    SETTINGS_DOC_KEY,
    BotSettings,
)


@dataclass
class SettingsRepository(BaseRepository):
    """Singleton document с настройками scheduler / рабочих часов / keywords / фильтров."""

    collection: str = SETTINGS_COLLECTION

    def setup_collections(self) -> None:
        self.ensure_index(
            self.collection,
            [(SETTINGS.key, 1)],
            unique=True,
            name="settings_key_unique",
        )
        self.ensure_defaults()

    def ensure_defaults(self) -> BotSettings:
        """Создаёт документ с дефолтами, если коллекция пустая или doc отсутствует."""
        document = self.find_one(self.collection, {SETTINGS.key: SETTINGS_DOC_KEY})
        if document is None:
            saved = self.save(DEFAULT_SETTINGS)
            print(
                f"⚙️ Settings defaults saved to `{self.collection}` "
                f"(poll={saved.poll_interval_minutes} min, "
                f"hours={saved.work_start_hour}-{saved.work_end_hour})"
            )
            return saved

        settings = self._from_document(document)
        if not self._document_is_complete(document):
            return self.save(settings)

        return settings

    def get(self) -> BotSettings:
        document = self.find_one(self.collection, {SETTINGS.key: SETTINGS_DOC_KEY})
        if document is None:
            return self.ensure_defaults()
        return self._from_document(document)

    def save(self, settings: BotSettings) -> BotSettings:
        self.update_one(
            self.collection,
            {SETTINGS.key: SETTINGS_DOC_KEY},
            {
                "$set": {
                    SETTINGS.key: SETTINGS_DOC_KEY,
                    SETTINGS.poll_interval_minutes: settings.poll_interval_minutes,
                    SETTINGS.work_start_hour: settings.work_start_hour,
                    SETTINGS.work_end_hour: settings.work_end_hour,
                    SETTINGS.keywords: list(settings.keywords),
                    SETTINGS.categories: list(settings.categories),
                    SETTINGS.max_bid_count: settings.max_bid_count,
                    SETTINGS.is_remote_job: settings.is_remote_job,
                    SETTINGS.skip_premium: settings.skip_premium,
                    SETTINGS.skip_personal: settings.skip_personal,
                    SETTINGS.scan_enabled: settings.scan_enabled,
                },
                "$unset": {"require_remote": "", "poll_enabled": ""},
            },
            upsert=True,
        )
        return settings

    def save_poll_interval(self, minutes: int) -> BotSettings:
        return self.save(replace(self.get(), poll_interval_minutes=minutes))

    def save_work_hours(self, start_hour: int, end_hour: int) -> BotSettings:
        return self.save(replace(self.get(), work_start_hour=start_hour, work_end_hour=end_hour))

    def save_max_bid_count(self, max_bid_count: int) -> BotSettings:
        return self.save(replace(self.get(), max_bid_count=max_bid_count))

    def save_scan_enabled(self, enabled: bool) -> BotSettings:
        return self.save(replace(self.get(), scan_enabled=enabled))

    def toggle_scan_enabled(self) -> BotSettings:
        current = self.get()
        return self.save(replace(current, scan_enabled=not current.scan_enabled))

    def toggle_is_remote_job(self) -> BotSettings:
        current = self.get()
        return self.save(replace(current, is_remote_job=not current.is_remote_job))

    def toggle_skip_premium(self) -> BotSettings:
        current = self.get()
        return self.save(replace(current, skip_premium=not current.skip_premium))

    def toggle_skip_personal(self) -> BotSettings:
        current = self.get()
        return self.save(replace(current, skip_personal=not current.skip_personal))

    def add_keywords(self, keywords: tuple[str, ...]) -> BotSettings:
        current = self.get()
        existing = {keyword.lower() for keyword in current.keywords}
        merged = list(current.keywords)
        for keyword in keywords:
            normalized = keyword.strip()
            if not normalized or normalized.lower() in existing:
                continue
            existing.add(normalized.lower())
            merged.append(normalized)
        return self.save(replace(current, keywords=tuple(merged)))

    def remove_keywords_at(self, indexes: tuple[int, ...]) -> BotSettings | None:
        current = self.get()
        keywords = list(current.keywords)
        unique = sorted(set(indexes), reverse=True)
        if not unique or any(index < 0 or index >= len(keywords) for index in unique):
            return None
        for index in unique:
            keywords.pop(index)
        return self.save(replace(current, keywords=tuple(keywords)))

    def add_categories(self, categories: tuple[str, ...]) -> BotSettings:
        current = self.get()
        existing = {category.lower() for category in current.categories}
        merged = list(current.categories)
        for category in categories:
            normalized = category.strip()
            if not normalized or normalized.lower() in existing:
                continue
            existing.add(normalized.lower())
            merged.append(normalized)
        return self.save(replace(current, categories=tuple(merged)))

    def remove_categories_at(self, indexes: tuple[int, ...]) -> BotSettings | None:
        current = self.get()
        categories = list(current.categories)
        unique = sorted(set(indexes), reverse=True)
        if not unique or any(index < 0 or index >= len(categories) for index in unique):
            return None
        for index in unique:
            categories.pop(index)
        return self.save(replace(current, categories=tuple(categories)))

    @staticmethod
    def _document_is_complete(document: dict) -> bool:
        return all(
            field_name in document
            for field_name in (
                SETTINGS.poll_interval_minutes,
                SETTINGS.work_start_hour,
                SETTINGS.work_end_hour,
                SETTINGS.keywords,
                SETTINGS.categories,
                SETTINGS.max_bid_count,
                SETTINGS.is_remote_job,
                SETTINGS.skip_premium,
                SETTINGS.skip_personal,
                SETTINGS.scan_enabled,
            )
        )

    @staticmethod
    def _from_document(document: dict) -> BotSettings:
        raw_keywords = document.get(SETTINGS.keywords, DEFAULT_SETTINGS.keywords)
        keywords = tuple(str(keyword) for keyword in raw_keywords)
        raw_categories = document.get(SETTINGS.categories, DEFAULT_SETTINGS.categories)
        categories = tuple(str(category) for category in raw_categories)

        return BotSettings(
            poll_interval_minutes=int(
                document.get(
                    SETTINGS.poll_interval_minutes,
                    DEFAULT_SETTINGS.poll_interval_minutes,
                )
            ),
            work_start_hour=int(
                document.get(
                    SETTINGS.work_start_hour,
                    DEFAULT_SETTINGS.work_start_hour,
                )
            ),
            work_end_hour=int(
                document.get(
                    SETTINGS.work_end_hour,
                    DEFAULT_SETTINGS.work_end_hour,
                )
            ),
            keywords=keywords,
            categories=categories,
            max_bid_count=int(
                document.get(SETTINGS.max_bid_count, DEFAULT_SETTINGS.max_bid_count)
            ),
            is_remote_job=SettingsRepository._is_remote_job_from_document(document),
            skip_premium=bool(
                document.get(SETTINGS.skip_premium, DEFAULT_SETTINGS.skip_premium)
            ),
            skip_personal=bool(
                document.get(SETTINGS.skip_personal, DEFAULT_SETTINGS.skip_personal)
            ),
            scan_enabled=SettingsRepository._scan_enabled_from_document(document),
        )

    @staticmethod
    def _is_remote_job_from_document(document: dict) -> bool:
        if SETTINGS.is_remote_job in document:
            return bool(document[SETTINGS.is_remote_job])
        if "require_remote" in document:
            return not bool(document["require_remote"])
        return DEFAULT_SETTINGS.is_remote_job

    @staticmethod
    def _scan_enabled_from_document(document: dict) -> bool:
        if SETTINGS.scan_enabled in document:
            return bool(document[SETTINGS.scan_enabled])
        if "poll_enabled" in document:
            return bool(document["poll_enabled"])
        return DEFAULT_SETTINGS.scan_enabled
