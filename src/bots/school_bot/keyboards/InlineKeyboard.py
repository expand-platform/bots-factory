from dataclasses import dataclass, field

from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

from bots.school_bot.bot.ButtonPrefixes import (
    BUTTON_CALLBACK_PREFIXES,
    ButtonCallbackPrefixes,
)


@dataclass
class InlineKeyboardBuilder:
    prefixes: ButtonCallbackPrefixes = field(default_factory=lambda: BUTTON_CALLBACK_PREFIXES)

    def create_plan_kb(
        self,
        user_id: int,
        button_texts: list[str],
    ) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardMarkup(row_width=2)
        keyboard.add(
            InlineKeyboardButton(
                text=button_texts[0],
                callback_data=f"{self.prefixes.plan_clear}{user_id}",
            ),
            InlineKeyboardButton(
                text=button_texts[1],
                callback_data=f"{self.prefixes.plan_update}{user_id}",
            ),
        )
        return keyboard
