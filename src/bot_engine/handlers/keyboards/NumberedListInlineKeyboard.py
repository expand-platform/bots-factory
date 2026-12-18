from dataclasses import dataclass

from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot_engine.handlers.keyboards.InlineKeyboardView import InlineKeyboardView


@dataclass
class NumberedListInlineKeyboard:
    """Numbered list text plus Add / Delete action buttons (reuse per list CRUD)."""

    title: str
    empty_text: str
    add_label: str
    delete_label: str
    add_callback: str
    delete_callback: str
    row_width: int = 2

    def action_keyboard(self) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardMarkup(row_width=self.row_width)
        keyboard.add(
            InlineKeyboardButton(text=self.add_label, callback_data=self.add_callback),
            InlineKeyboardButton(
                text=self.delete_label, callback_data=self.delete_callback
            ),
        )
        return keyboard

    def render(self, items: tuple[str, ...]) -> InlineKeyboardView:
        lines = [self.title, ""]
        if not items:
            lines.append(self.empty_text)
        else:
            lines.extend(
                f"{index}. {name}" for index, name in enumerate(items, start=1)
            )
        return InlineKeyboardView(
            text="\n".join(lines),
            inline_keyboard=self.action_keyboard(),
        )

    def render_text(self, body: str) -> InlineKeyboardView:
        text = f"{self.title}\n\n{body}" if body.strip() else f"{self.title}\n\n{self.empty_text}"
        return InlineKeyboardView(
            text=text,
            inline_keyboard=self.action_keyboard(),
        )
