from dataclasses import dataclass

from telebot import TeleBot
from telebot.types import Message

from bot_engine.bot.Bot import BaseBot


@dataclass
class FeatureHandler:
    """Shared Telegram feature-handler lifecycle for bot subclasses."""

    bot: BaseBot
    messages: dict[str, list[str]]

    @property
    def telebot(self) -> TeleBot:
        return self.bot._bot

    def _enter(self, user_id: int, chat_id: int, state) -> None:
        self.telebot.set_state(user_id=user_id, chat_id=chat_id, state=state)

    def _leave(self, message: Message, state=None) -> None:
        if state is not None:
            state.delete()
            return
        self.telebot.delete_state(message.from_user.id, message.chat.id)

    def _retry(
        self,
        message: Message,
        message_key: str,
        format_variables: dict | None = None,
    ) -> None:
        self.bot._send_message(
            chat_id=message.chat.id,
            messages=self.messages[message_key],
            format_variables=format_variables,
        )
