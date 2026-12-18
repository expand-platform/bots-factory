from abc import ABC
from dataclasses import dataclass
from typing import Any, Optional

from pymongo.collection import Collection
from pymongo.database import Database as MongoDatabase

from bot_engine.database.Database import BaseDatabase


@dataclass
class BaseRepository(ABC):
    """
    Domain collection access on top of an existing Database instance.

    Does not open MongoClient — uses `database.get_mongo_db()`.
    """

    database: BaseDatabase
    collection: str = ""

    def __post_init__(self) -> None:
        self.setup_collections()

    def setup_collections(self) -> None:
        """Override: create indexes, seed meta documents."""
        pass

    def mongo_db(self) -> MongoDatabase:
        return self.database.get_mongo_db()

    def get_collection(self, name: str | None = None) -> Collection:
        return self.mongo_db()[name or self.collection]

    def find_one(self, collection: str, filter_query: dict[str, Any]) -> Optional[dict[str, Any]]:
        return self.get_collection(collection).find_one(filter_query)

    def find(
        self,
        collection: str,
        filter_query: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        return list(self.get_collection(collection).find(filter_query or {}))

    def insert_one(self, collection: str, document: dict[str, Any]) -> Any:
        return self.get_collection(collection).insert_one(document)

    def delete_many(
        self,
        collection: str,
        filter_query: dict[str, Any] | None = None,
    ) -> int:
        result = self.get_collection(collection).delete_many(filter_query or {})
        return result.deleted_count

    def update_one(
        self,
        collection: str,
        filter_query: dict[str, Any],
        update: dict[str, Any],
        *,
        upsert: bool = False,
    ) -> Any:
        return self.get_collection(collection).update_one(
            filter_query,
            update,
            upsert=upsert,
        )

    def update_many(
        self,
        collection: str,
        filter_query: dict[str, Any],
        update: dict[str, Any],
    ) -> int:
        result = self.get_collection(collection).update_many(filter_query, update)
        return result.modified_count

    def ensure_index(self, collection: str, keys: list[tuple[str, int]], **index_kwargs: Any) -> str:
        return self.get_collection(collection).create_index(keys, **index_kwargs)
