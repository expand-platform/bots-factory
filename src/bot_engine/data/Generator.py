from dataclasses import dataclass

@dataclass
class UserAction:
    SLASH_COMMAND = "slash_command"
    STATE = "state"
    INLINE_KEYBOARD = "inline_keyboard"
    REPLY_KEYBOARD = "reply_keyboard"


@dataclass
class Activation:
    BEFORE_MESSAGE = "before_message"
    AFTER_MESSAGE = "after_message"


@dataclass
class SendWithMessage:
    FIRST = "first_message"
    LAST = "last_message"
