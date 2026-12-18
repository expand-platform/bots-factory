from dataclasses import dataclass

from bot_engine.handlers.keyboards.NumberedListInlineKeyboard import (
    NumberedListInlineKeyboard,
)
from bot_engine.handlers.keyboards.InlineKeyboardView import InlineKeyboardView
from bots.freelance_bot.config.BotButtons import (
    CATEGORY_ADD_CALLBACK,
    CATEGORY_DELETE_CALLBACK,
)
from bots.freelance_bot.config.BotMessages import SETTINGS_MESSAGES
from bots.freelance_bot.models.StoredSkill import StoredSkillGroup


@dataclass
class CategoriesInlineKeyboard(NumberedListInlineKeyboard):
    selected_mark: str = "✓"
    unselected_mark: str = "✗"
    watched_mark: str = "✓"
    unwatched_mark: str = "✗"

    @classmethod
    def from_messages(cls, messages: dict) -> "CategoriesInlineKeyboard":
        return cls(
            title=messages[SETTINGS_MESSAGES.categories_title][0],
            empty_text=messages[SETTINGS_MESSAGES.categories_empty][0],
            add_label=messages[SETTINGS_MESSAGES.category_add_button][0],
            delete_label=messages[SETTINGS_MESSAGES.category_delete_button][0],
            add_callback=CATEGORY_ADD_CALLBACK,
            delete_callback=CATEGORY_DELETE_CALLBACK,
            selected_mark=messages[SETTINGS_MESSAGES.category_selected_mark][0],
            unselected_mark=messages[SETTINGS_MESSAGES.category_unselected_mark][0],
            watched_mark=messages[SETTINGS_MESSAGES.skill_watched_mark][0],
            unwatched_mark=messages[SETTINGS_MESSAGES.skill_unwatched_mark][0],
        )

    def render_catalog(
        self, groups: tuple[StoredSkillGroup, ...]
    ) -> InlineKeyboardView:
        return self.render_text(self.format_catalog(groups))

    def format_catalog(self, groups: tuple[StoredSkillGroup, ...]) -> str:
        if not groups:
            return ""

        lines: list[str] = []
        for index, group in enumerate(groups, start=1):
            group_mark = (
                self.selected_mark if group.is_selected else self.unselected_mark
            )
            lines.append(f"{index}. {group_mark} {group.name}")
            if not group.is_selected:
                continue
            for skill_index, skill in enumerate(group.skills, start=1):
                skill_mark = (
                    self.watched_mark if skill.is_watched else self.unwatched_mark
                )
                lines.append(
                    f"   {index}.{skill_index} {skill.name} {skill_mark}"
                )
        return "\n".join(lines)
