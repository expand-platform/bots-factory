from dataclasses import dataclass

from telebot.types import InlineKeyboardMarkup


@dataclass(frozen=True)
class InlineKeyboardView:
    text: str
    inline_keyboard: InlineKeyboardMarkup | None = None
