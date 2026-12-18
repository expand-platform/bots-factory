from dataclasses import dataclass, asdict
from typing import Optional
from datetime import datetime

# ? telebot
from telebot.types import Message

# ? configs
from bot_engine.config.BotConfig import BaseBotConfig

# ? engine
from bot_engine.data.Users import AccessLevel
from bot_engine.data.bot_list import BOT_LIST
from bots.school_bot.users.types import StudentScheme


@dataclass
class UserScheme:
    first_name: str = "first_name"
    username: str = "username"

    user_id: str = "user_id"
    chat_id: str = "chat_id"

    access_level: str = "access_level"

    language: str = "language"
    is_premium: str = "is_premium"

    joined: str = "joined"
    last_seen: str = "last_seen"


@dataclass
class User:
    first_name: str
    username: str

    user_id: int
    chat_id: int

    access_level: str

    language: str
    is_premium: bool

    joined_at: str
    last_seen: str

    def to_dict(self):
        dict = asdict(self)
        return dict


@dataclass
class Student(User):
    real_name: str
    payment_amount: int
    payment_status: int
    max_lessons: int
    plan: str = ""


@dataclass
class NewUser:
    """creates user from it's message data or from database"""
    bot_config: BaseBotConfig

    message: Optional[Message]
    database_user: Optional[dict[str, str | int | bool]]

    access_level: str = AccessLevel.USER

    def create_user(
        self,
    ) -> User | Student:
        """crafts user data depending on given source of data"""
        first_name = user_id = chat_id = username = None
        joined = last_seen = datetime.now()
        language = self.bot_config.default_language
        access_level = self.access_level
        is_premium = False

        if self.message:
            first_name = self.message.from_user.first_name
            username = self.message.from_user.username

            user_id = self.message.from_user.id
            chat_id = self.message.chat.id

        elif self.database_user:            
            first_name = self.database_user["first_name"]
            username = self.database_user["username"]

            user_id = self.database_user["user_id"]
            chat_id = self.database_user["chat_id"]

        if user_id == self.bot_config.super_admin_id:
            access_level, is_premium = self.make_admin(
                access_level=AccessLevel.SUPER_ADMIN
            )

        elif user_id in self.bot_config.admin_ids:
            access_level, is_premium = self.make_admin(access_level=AccessLevel.ADMIN)

        user = User(
            first_name=first_name,
            username=username or None,
            access_level=access_level,
            user_id=user_id,
            chat_id=chat_id,
            language=language,
            is_premium=is_premium,
            joined_at=joined,
            last_seen=last_seen,
        )

        if self.bot_config.active_bot == BOT_LIST.SCHOOL_BOT and access_level == AccessLevel.USER:
            user = self.make_student()

        return user

    def make_admin(
        self, access_level: str = AccessLevel.SUPER_ADMIN
    ) -> list[str | bool]:
        """set access level and premium privileges"""
        is_premium = True
        return [access_level, is_premium]

    def make_student(self) -> Student:
        if self.message:
            first_name = self.message.from_user.first_name
            real_name = first_name
            username = self.message.from_user.username
            user_id = self.message.from_user.id
            chat_id = self.message.chat.id
            access_level = self.access_level
            user_language = self.bot_config.default_language
            is_premium = False
            joined_at = datetime.now()
            last_seen = joined_at
            payment_amount = 3200
            payment_status = False
            max_lessons = 4
            plan = ""

        else:
            real_name = self.database_user.get(StudentScheme.real_name) or ""
            first_name = self.database_user[StudentScheme.first_name]
            username = self.database_user[StudentScheme.username]
            user_id = self.database_user[StudentScheme.user_id]
            chat_id = self.database_user[StudentScheme.chat_id]
            access_level = self.database_user[StudentScheme.access_level]
            payment_amount = self.database_user[StudentScheme.payment_amount]
            payment_status = self.database_user[StudentScheme.payment_status]
            max_lessons = self.database_user[StudentScheme.max_lessons]
            plan = self.database_user.get(StudentScheme.plan) or ""
            user_language = self.database_user.get(StudentScheme.language) or self.bot_config.default_language
            is_premium = self.database_user.get(StudentScheme.is_premium) or 0
            last_seen = self.database_user.get(StudentScheme.last_seen) or datetime.now()
            joined_at = self.database_user.get(StudentScheme.joined_at) or datetime.now()

        return Student(
            real_name=real_name,
            first_name=first_name,
            username=username,
            access_level=access_level,
            user_id=user_id,
            chat_id=chat_id,
            language=user_language,
            is_premium=is_premium,
            joined_at=joined_at,
            last_seen=last_seen,
            payment_amount=payment_amount,
            payment_status=payment_status,
            max_lessons=max_lessons,
            plan=plan,
        )

# @dataclass
# class UserManager:
#     def make_student(self, user: User) -> NewStudent:
#         user_dict = user.to_dict()

#         return NewStudent(
#             first_name=user_dict[UserScheme.first_name],
#             username=user_dict[UserScheme.username],
#             access_level=user_dict[UserScheme.access_level],
#             user_id=user_dict[UserScheme.user_id],
#             chat_id=user_dict[UserScheme.chat_id],
#             language=user_dict[UserScheme.language],
#             is_premium=user_dict[UserScheme.is_premium],
#             joined=user_dict[UserScheme.joined],
#             last_seen=user_dict[UserScheme.last_seen],

#             payment_amount=3200,
#             payment_status=False,
#             max_lessons = 4,
#         )


@dataclass
class UserDataFromMessage:
    user_message: Message

    def get_first_name(self) -> str:
        """return user first_name"""
        return self.user_message.from_user.first_name or "not set"

    def get_username(self) -> str | None:
        """returns user @username"""
        return self.user_message.from_user.username or None
