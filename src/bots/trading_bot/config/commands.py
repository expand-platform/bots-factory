from dataclasses import dataclass

@dataclass
class GuestCommands:
    start: str = "start_guests"

@dataclass
class UserCommands:
    start: str = "start"
    info: str = "info"

@dataclass
class AdminCommands:
    pass


GUEST_COMMANDS = GuestCommands()
USER_COMMANDS = UserCommands()
ADMIN_COMMANDS = AdminCommands()
