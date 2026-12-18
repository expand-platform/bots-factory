from datetime import datetime, timedelta
from dataclasses import dataclass
from typing import TYPE_CHECKING
import re

# ? engine
from bot_engine.config.BotConfig import BaseBotConfig

if TYPE_CHECKING:
    from bot_engine.database.Database import BaseDatabase

VERSION_NUMBER_PATTERN = re.compile(r"^\d+(?:\.\d+)?$")

#! костыль, работает только для ру
MONTHS_RU = {
    1: "января",
    2: "февраля",
    3: "марта",
    4: "апреля",
    5: "мая",
    6: "июня",
    7: "июля",
    8: "августа",
    9: "сентября",
    10: "октября",
    11: "ноября",
    12: "декабря",
}


@dataclass
class VersionManager:
    db: "BaseDatabase"
    config: BaseBotConfig

    @staticmethod
    def is_valid_version_number(value: str) -> bool:
        return bool(VERSION_NUMBER_PATTERN.match(value.strip()))

    def get_latest_versions(self, versions_limit: int = 3):
        mongodb_objects = self.get_latest_versions_objects(versions_limit)
        return self.prepare_version_messages(mongodb_objects)

    def get_latest_versions_objects(self, versions_limit: int = 3):
        self.versions_collection = self.db.get_all(collection_name="versions")
        latest_versions = list(
            self.db._database.versions_collection.find({})
            .sort("id", -1)
            .limit(versions_limit)
        )

        latest_versions.reverse()
        print("🐍 latest_versions from mongo: ", latest_versions)

        return latest_versions

    def send_new_version_update(self, version_number: str, changelog: str):
        now = datetime.now()

        if self.config == "production":
            now = now + timedelta(hours=3)

        current_time = now.strftime(f"%d {MONTHS_RU[now.month]}, %H:%M")
        versions_count = self.db._database.versions_collection.count_documents({})

        new_update = {
            "id": versions_count + 1,
            "date": current_time,
            "version": version_number,
            "changelog": changelog,
        }

        self.db._database.versions_collection.insert_one(new_update)
        print(f"⌛ New version { version_number } published! ")

    def prepare_version_messages(self, mongoDB_objects: list[dict]) -> list[dict]:
        prepared_version_messages = []

        for object in mongoDB_objects:
            version_message = f"*v{ object["version"] }* ({ object["date"] })\n\n{ object["changelog"] }"
            # print("🐍 new formatted object: ", version_message)

            prepared_version_messages.append(version_message)

        return prepared_version_messages
