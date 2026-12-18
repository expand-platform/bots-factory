from dataclasses import dataclass

@dataclass
class GuestCommands:
    start: str = "start_guests"

@dataclass
class UserCommands:
    start: str = "start"
    schedule: str = "schedule"
    payment: str = "payment"
    card: str = "card"
    plan: str = "plan"
    version: str = "version"

@dataclass
class AdminCommands:
    ps: str = "ps" # payment_stats
    nv: str = "nv" # new version
    us: str = "us" # update schedule
    cs: str = "cs" # clean schedule
    uu: str = "uu" # update user
    payment: str = "payment"
    ru: str = "ru" # remove user
    plan: str = "plan"


GUEST_COMMANDS = GuestCommands()
USER_COMMANDS = UserCommands()
ADMIN_COMMANDS = AdminCommands()
