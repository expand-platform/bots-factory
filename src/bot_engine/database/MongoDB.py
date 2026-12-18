from dataclasses import dataclass, field
from typing import Any, List, Literal, Optional

from pymongo import MongoClient, ASCENDING
from pymongo.collection import Collection
from pymongo.database import Database

# ? bot engine
from bot_engine.users.User import User
from bot_engine.data.Actions import UserAction
from bot_engine.data.Database import DB_COLLECTIONS


#! Логгируем и сохраняем действия пользователя (при каждом action'е):
#! Слеш команда, ответ на кнопку, ввод данных
#! Сохраняем в коллекцию actions
#! Затем просто собираем необходимую статистику и формируем отчёты в других /командах
#! Также можно просто смотреть последние 50-100 записей через /команду


@dataclass
class MongoDB:
    """MongoDB driver"""

    TOKEN: str
    DATABASE_NAME: str
    SUPER_ADMIN_ID: int
    MAX_CONNECTIONS: int = 1
    USER_COLLECTION: str = "users"
    ACTIONS_COLLECTION: str = "actions"

    _database: Database = field(init=False)
    _client: MongoClient = field(init=False)

    def __post_init__(self):
        self._client = MongoClient(self.TOKEN, maxPoolSize=self.MAX_CONNECTIONS)
        self._database = self._client[self.DATABASE_NAME]

        self.users_collection: Collection = self._database[self.USER_COLLECTION]
        self.actions_collection: Collection = self._database[self.ACTIONS_COLLECTION]

        self.versions_collection: Collection = self._database["versions"]
        self.schedule_collection: Collection = self._database["schedule"]

        print(f"🏗 База данных {self.DATABASE_NAME} подключена!")

    """ FIND """
    def get_one(self, key: str, value: str | int | bool, collection_name: str = DB_COLLECTIONS.users):
        collection = self._database[collection_name]
        find_filter = {key: value}
        
        return collection.find_one(filter=find_filter)
    
    def get_all(self, collection_name: str = DB_COLLECTIONS.users) -> list[dict[str, Any]]:
        """get all documents from collection"""
        return list(self._database[collection_name].find({}))

    def get_sort_limit(
        self,
        collection_name: str = DB_COLLECTIONS.users,
        limit: int = 0,
        sort_by: Optional[str] = None,
        order=ASCENDING,
    ) -> list[dict[str, Any]] | dict:
        """ get document(s) from a given collection """
        collection = self._database[collection_name]

        if not sort_by and limit:
            return list(collection.find({}))

        if limit:
            return list(collection.find({}).limit(limit=limit))

        if sort_by and order:
            return list(collection.find({}).sort(sort_by, order).limit(limit=limit))

        if limit and sort_by and order:
            return list(collection.find({}).sort(sort_by, order).limit(limit=limit))
        
    """ UPDATE """
    def update_one(self, filter_key, filter_value, update_key: str, update_value: str|int|bool, collection_name: str = DB_COLLECTIONS.users):
        collection = self._database[collection_name]
        
        find_filter = {filter_key: filter_value}
        update_filter = {"$set": {update_key:update_value}}
        print("🐍 update_one ~ find_filter",find_filter)
        print("🐍 update_one ~ update_filter",update_filter)
        
        return collection.update_one(filter=find_filter, update=update_filter)
        

    def count(self, collection_name: str = "users", count_filter: dict = {}) -> int:
        """counts user by specific criteria"""
        return self._database[collection_name].count_documents(filter=count_filter)
    
    def show_users(self):
        print(f"Коллекция юзеров: {list(self.users_collection.find({}))}")

    def get_users(self) -> list[dict[str, Any]]:
        """gets all users from DB"""
        db_users: list[dict[str, Any]] = list(self.users_collection.find({}))

        if db_users:
            return db_users

        else:
            print("🟥 No users in DB!")
            return []

    def check_if_user_exists(self, user_id: int):
        """returns True if user is in the collection, False - if not"""
        user = self.users_collection.find_one({"user_id": user_id})

        if user:
            return True
        else:
            return False

    def add_user(self, new_user: User) -> None:
        """MongoDB принимает только dict"""
        is_user_in_db = self.check_if_user_exists(new_user.user_id)
        # print("🐍 user_is_in_db", is_user_in_db)

        if not is_user_in_db:
            self.users_collection.insert_one(new_user.to_dict())
            print(f"🟢 Юзер с id { new_user.user_id } сохранён в БД")
        else:
            print(f"🟡 Юзер с id { new_user.user_id } уже есть в БД")

    """ UPDATE """

    def update_user(self, user_id: int, key: str, value: str | int | bool):
        filter_by_id = {"user_id": user_id}
        update_operation = {"$set": {key: value}}

        self.users_collection.update_one(filter=filter_by_id, update=update_operation)

    """ REMOVE """

    def remove_user(self, user_id: int) -> None:
        filter = {"user_id": user_id}
        self.users_collection.delete_one(filter=filter)
        print(f"User removed from MongoDB!")

    """ ADMIN """

    def clean_users(self):
        delete_filter = {"user_id": {"$nin": [self.SUPER_ADMIN_ID]}}

        self.users_collection.delete_many(filter=delete_filter)
        print(f"🧹 Коллекция users очищена (все, кроме админа {self.SUPER_ADMIN_ID})!")

    def save_action(self, user_action: UserAction):
        self.actions_collection.insert_one(user_action.to_dict())
        # print(f"✍ Action saved!")
