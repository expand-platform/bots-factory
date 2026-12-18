from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from telebot.types import Message

# ? mongodb
from pymongo.results import UpdateResult

from bot_engine.config.BotConfig import BaseBotConfig
from bot_engine.data.Database import DB_COLLECTIONS
from bot_engine.users.User import (
    User,
    UserDataFromMessage,
    NewUser,
    Student,
    UserScheme,
)
from bot_engine.database.MongoDB import MongoDB
from bot_engine.database.Cache import Cache
from bot_engine.data.Users import AccessLevel
from bot_engine.data.Actions import UserAction
from bot_engine.data.Database import DB_ADAPTERS

# ? plugins
from bot_engine.database.VersionManager import VersionManager


@dataclass
class BaseDatabase:
    """
    Higher-level class for manipulating data in Database

    DB inlcudes MongoDB (remote data) and Cache (locale data) - users, products, versions

    Cache is used for fast data lookup (no need to send reduntant database requests)

    Cache and MongoDB are private classes
    Don't use them. Instead, user predefined methods like add_user or remove_user

    """

    #! in future: add support for multiple drivers: mongoDB or SQLite3 or another driver
    TOKEN: str
    DATABASE_NAME: str
    SUPER_ADMIN_ID: int
    ADMIN_IDS: list[int] | int
    BOT_CONFIG: BaseBotConfig
    USER_IDS: Optional[list[int]] = None

    adapter: str = DB_ADAPTERS.MONGODB
    _database: MongoDB = field(init=False)

    # ? plugins / components
    _cache: Cache = field(init=False)
    versions_manager: VersionManager = field(init=False)

    def __post_init__(self):
        self.setup_database()

    def get_mongo_db(self):
        """Shared pymongo database — reuse for bot repositories instead of a new MongoClient."""
        return self._database._database

    # ? inital setup
    def setup_database(self):
        """runs post init setup"""
        self.set_adapter()
        self.enable_plugins()

    def set_adapter(self):
        if self.adapter == DB_ADAPTERS.MONGODB:
            self._database = MongoDB(
                TOKEN=self.TOKEN,
                DATABASE_NAME=self.DATABASE_NAME,
                SUPER_ADMIN_ID=self.SUPER_ADMIN_ID,
            )
        else:
            print("❌CRITICAL: another database adapters is not found")
            pass
        
    
    def enable_plugins(self):
        """enables database plugins / components"""
        self._cache = Cache(SUPER_ADMIN_ID=self.SUPER_ADMIN_ID)
        self.versions_manager = VersionManager(self, config=self.BOT_CONFIG)
        
    """ FIND """
    def find_one(
        self,
        key: str,
        value: int | str | bool,
        collection_name: str = DB_COLLECTIONS.users,
    ) -> User | Student | dict:
        return self._database.get_one(key=key, value=value, collection_name=collection_name)

    def get_all(self, collection_name: str = DB_COLLECTIONS.users):
        """get all documents from table / collection"""
        return self._database.get_all(collection_name=collection_name)

    def get_users(self) -> list[Student]:
        """get the list with all users from cache"""
        return self._cache._cached_users
    
    """ UPDATE """
    def update_one(self, 
        find_key:str,
        find_value:int | str | bool,
        
        update_key: str,
        update_value: int | str | bool,
        
        collection_name: str = DB_COLLECTIONS.users
    ) -> UpdateResult:
        return self._database.update_one(filter_key=find_key, filter_value=find_value, update_key=update_key, update_value=update_value, collection_name=collection_name)

    """ USERS """
    def add_user(self, new_user: User):
        self._database.add_user(new_user)
        self._cache.cache_user(new_user)

    def add_users(self, users: list[User]):
        """saves user to MongoDB and Cache"""
        for user in users:
            self._database.add_user(user)
            self._cache.cache_user(user)

    def create_user(
        self,
        message: Optional[Message] = None,
        database_user: Optional[dict[str, str | int | bool]] = None,
    ) -> User | Student:
        access_level = None
        new_user = None

        # print("🐍 database_user (Database.py)", database_user)

        if message:
            # print("message (Database.py)")
            access_level = self.set_access_level(user_id=message.from_user.id)
            new_user = NewUser(
                bot_config=self.BOT_CONFIG,
                access_level=access_level,
                message=message,
                database_user=None,
            ).create_user()

        elif database_user:
            # print("database user (Database.py)")
            access_level = self.set_access_level(
                user_id=database_user.get(UserScheme.user_id)
            )
            new_user = NewUser(
                bot_config=self.BOT_CONFIG,
                access_level=access_level,
                message=None,
                database_user=database_user,
            ).create_user()
        # print("New user (Database.py):", new_user)

        return new_user

    def get_active_user(self, message: Message) -> Student:
        """get saved active user or create a new user"""
        active_user = self._cache.find_active_user_in_cache(user_id=message.chat.id)

        # ? if no user, create it from message
        if active_user is None:
            print(f"👀 Wow, there's someone new here..")
            active_user = self.create_user(message)
            self._database.add_user(active_user)
            self.cache_user(active_user)

        return active_user
    
    def set_access_level(self, user_id: int) -> str:
        """sets user access level"""
        access_level = AccessLevel.USER

        if user_id == self.BOT_CONFIG.super_admin_id:
            access_level = AccessLevel.SUPER_ADMIN

        elif (
            user_id in self.BOT_CONFIG.admin_ids or user_id == self.BOT_CONFIG.admin_ids
        ):
            access_level = AccessLevel.ADMIN

        # ? in cases when bot is closed from other users
        elif self.USER_IDS:
            if user_id in self.USER_IDS or user_id == self.USER_IDS:
                access_level = AccessLevel.USER
            else:
                access_level = AccessLevel.GUEST

        return access_level

    def cache_user(self, user: User):
        """cache user in Cache"""
        self._cache.cache_user(user)
        print(f"🤿 User {user.first_name} cached!")

    #! Автоматически детектить админов и суперадминов по их user_id
    def cache_users(self) -> None:
        """
        Caches users from database

        1. Cleans cache
        2. Fetches users from a DB
        3. Cache users

        """

        self._cache.clean_users()

        database_users = self._database.get_users()
        print(f"✨ Users in Database: { len(database_users) }")

        if database_users:
            for user in database_users:
                new_user = self.create_user(database_user=user)
                self._cache.cache_user(new_user)

            print(f"👥 Users in cache: { len(self._cache._cached_users) }")
        else:
            print("✖ Cache is empty!")

    def update_user(self, user_id: int, key: str, value: str | int | bool):
        self._database.update_user(user_id, key=key, value=value)
        self._cache.update_user(user_id, key=key, value=value)

    def update_user_profile(self, message: Optional[Message]):
        """updates user profile from telegram message"""
        profile = UserDataFromMessage(message)

        first_name = profile.get_first_name()
        username = profile.get_username()
        last_seen = datetime.now()

        # ? update user in DB
        self.update_user(message.from_user.id, "first_name", first_name)
        self.update_user(message.from_user.id, "username", username)
        self.update_user(message.from_user.id, "last_seen", last_seen)

    """ ACTIONS """
    def save_action(self, user_action: UserAction):
        self._database.save_action(user_action)

    """ REMOVE / DELETE """
    def clean_users(self):
        """cleans users in MongoDB and Cache"""
        self._database.clean_users()
        self._cache.clean_users()

    def remove_user(self, user_id: int) -> None:
        self._database.remove_user(user_id)
        self._cache.remove_user(user_id)
        print(f"User fully removed from Database!")

    """ BULK """
    def bulk_update_time(self, collection: str = "users"):
        date_format = "%A, %d.%m.%Y %H:%M:%S"
        updated_count = 0

        documents = list(self._database._database[collection].find({}))
        count = len(documents)
        print("🐍 documents counted: ", count)

        for document in list(documents):
            updates = {}

            for field in ["joined", "last_seen", "time"]:
                if field in document and isinstance(document[field], str):
                    try:
                        parsed_date = datetime.strptime(document[field], date_format)
                        updates[field] = parsed_date
                    except Exception as e:
                        print(
                            f"❌ Не удалось распарсить {field} для user_id={document.get('user_id')}: {e}"
                        )

            if updates:
                self._database._database[collection].update_one(
                    {"user_id": document["user_id"]}, {"$set": updates}
                )
                updated_count += 1

        print(f"✅ Обновлено {updated_count} документов из коллекции {collection}.")

    def bulk_update(
        self, key: str, value: str | int | bool, collection: Optional[str] = "users"
    ):
        """updates each document (user, product) in DB"""
        documents_updated = 0
        documents = list(self._database._database[collection].find({}))
        # print("🐍 users found: ", len(documents))

        for document in documents:
            self._database._database[collection].update_one(
                {self.BOT_CONFIG.user_id: document[self.BOT_CONFIG.user_id]},
                {"$set": {key: value}},
            )
            documents_updated += 1

        print(f"✅ Обновлено {documents_updated} документов из коллекции {collection}!")

    def bulk_update_users(self):
        """update each user in DB"""
        users = self._database.get_users()

        for user in users:
            self._database.update_user(
                user_id=user["user_id"], key="username", value=""
            )

    def bulk_delete_key(self, key: str, collection: Optional[str] = "users"):
        documents_updated = 0
        documents = list(self._database._database[collection].find({}))
        # print("🐍 users found: ", len(documents))

        for document in documents:
            result = self._database._database[collection].update_one(
                {"user_id": document["user_id"]}, {"$unset": {key: ""}}
            )
            if result.modified_count > 0:
                documents_updated += 1

        print(
            f"✅ Удалено ключей у {documents_updated} документов из коллекции {collection}!"
        )

    def bulk_delete(
        self,
        key: Optional[str] = None,
        value: Optional[str] = None,
        user_id: Optional[int] = None,
        collection: Optional[str] = "users",
    ):
        documents_deleted = 0
        documents = list(self._database._database[collection].find({}))
        print("🐍 documents found: ", len(documents))

        for document in documents:
            result = self._database._database[collection].delete_one(
                filter={"user_id": user_id}
            )

            if result.deleted_count > 0:
                documents_deleted += 1

        print(f"✅ Удалено {documents_deleted} документов из коллекции {collection}!")


@dataclass
class DBHelpers:
    pass