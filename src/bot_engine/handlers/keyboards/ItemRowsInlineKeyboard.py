from dataclasses import dataclass

from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot_engine.handlers.keyboards.InlineKeyboardView import InlineKeyboardView


@dataclass
class ItemRowsInlineKeyboard:
    """One inline row per item: label + delete (reuse per list with per-row actions)."""

    title: str
    empty_text: str
    delete_label: str
    show_prefix: str
    delete_prefix: str
    max_label_length: int = 32
    row_width: int = 2

    def render(self, items: tuple[str, ...]) -> InlineKeyboardView:
        if not items:
            return InlineKeyboardView(
                text=f"{self.title}\n\n{self.empty_text}",
                inline_keyboard=None,
            )

        return InlineKeyboardView(
            text=self.title,
            inline_keyboard=self._build_inline_keyboard(items),
        )

    def parse_delete_index(self, callback_data: str) -> int | None:
        prefix = f"{self.delete_prefix}-"
        if not callback_data.startswith(prefix):
            return None
        try:
            return int(callback_data.removeprefix(prefix))
        except ValueError:
            return None

    def _build_inline_keyboard(self, items: tuple[str, ...]) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardMarkup(row_width=self.row_width)
        limit = self.max_label_length

        for index, item in enumerate(items):
            label = item if len(item) <= limit else f"{item[: limit - 3]}..."
            keyboard.add(
                InlineKeyboardButton(
                    text=label,
                    callback_data=f"{self.show_prefix}-{index}",
                ),
                InlineKeyboardButton(
                    text=self.delete_label,
                    callback_data=f"{self.delete_prefix}-{index}",
                ),
            )

        return keyboard
