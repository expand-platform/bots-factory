from dataclasses import dataclass, field


@dataclass
class UserInfo:
    first_name: str = "first_name"
    username: str = "username"
    access_level: str = "access_level"

    user_id: str = "user_id"
    chat_id: str = "chat_id"

    language: str = "language"
    is_premium: str = "is_premium"

    joined: str = "joined"
    last_seen: str = "last_seen"


@dataclass
class UserAction:
    SLASH_COMMAND: str = "slash_command"
    STATE: str = "state"
    INLINE_KEYBOARD: str = "inline_keyboard"
    REPLY_KEYBOARD: str = "reply_keyboard"
    TEXT_INPUT: str = "input"


@dataclass
class CreateUserFrom:
    message: str = "message"
    database: str = "database"


@dataclass
class AccessLevel:
    SUPER_ADMIN: str = "super_admin"
    ADMIN: str = "admin"
    USER: str = "user"
    GUEST: str = "guest"


@dataclass
class CreateMethod:
    MESSAGE = "message"
    DATABASE = "database"


USER_INFO = UserInfo()
USER_ACTIONS = UserAction()
CREATE_USER_FROM = CreateUserFrom()
ACCESS_LEVEL = AccessLevel()
