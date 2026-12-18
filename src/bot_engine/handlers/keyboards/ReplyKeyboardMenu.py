from dataclasses import dataclass
from typing import Any, Optional

from telebot import TeleBot

from bot_engine.handlers.ReplyKeyboard import ReplyKeyboardHandlers


@dataclass
class ReplyKeyboardMenu:
    """Send a locale reply-keyboard menu; optional state clear before send."""

    reply: ReplyKeyboardHandlers
    messages: dict[str, list[str]]
    telebot: TeleBot

    def send_menu(
        self,
        chat_id: int,
        message_key: str,
        button_keys: list[str],
        *,
        user_id: int | None = None,
        row_width: int = 1,
        format_variables: Optional[Any] = None,
        clear_state: bool = False,
        label_indexes: Optional[dict[str, int]] = None,
    ) -> None:
        if clear_state and user_id is not None:
            self.telebot.delete_state(user_id, chat_id)
        self.reply.send_reply_keyboard(
            chat_id=chat_id,
            messages=self.messages[message_key],
            button_keys=button_keys,
            row_width=row_width,
            format_variables=format_variables,
            label_indexes=label_indexes,
        )
