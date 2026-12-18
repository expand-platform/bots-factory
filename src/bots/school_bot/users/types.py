from dataclasses import dataclass


@dataclass
class UserScheme:
    first_name: str = "first_name"
    username: str = "username"

    user_id: str = "user_id"
    chat_id: str = "chat_id"

    access_level: str = "access_level"
    joined_at: str = "joined_at"

    language: str = "language"
    is_premium: str = "is_premium"
    last_seen: str = "last_seen"


@dataclass
class StudentScheme(UserScheme):
    real_name: str = "real_name"

    payment_amount: str = "payment_amount"
    payment_status: str = "payment_status"

    max_lessons: str = "max_lessons"

    plan: str = "plan"
    stats: str = "stats"
