from dataclasses import dataclass


@dataclass
class GuestCommands:
    start: str = "start_guests"


@dataclass
class UserCommands:
    start: str = "start"


@dataclass
class AdminCommands:
    start: str = "start"
    parse: str = "parse"
    today: str = "today"
    settings: str = "settings"
    clean: str = "clean"
    categories: str = "categories"
    scheduled: str = "scheduled"


GUEST_COMMANDS = GuestCommands()
USER_COMMANDS = UserCommands()
ADMIN_COMMANDS = AdminCommands()
