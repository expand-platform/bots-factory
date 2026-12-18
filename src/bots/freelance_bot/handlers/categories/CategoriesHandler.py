from collections.abc import Callable
from dataclasses import dataclass, field

from telebot.types import CallbackQuery, Message

from bot_engine.handlers.FeatureHandler import FeatureHandler
from bot_engine.handlers.ReplyKeyboard import ReplyKeyboardHandlers
from bots.freelance_bot.bot.states.CategoryStates import CategoryStates
from bots.freelance_bot.config.BotButtons import (
    BOT_BUTTONS,
    CATEGORY_ADD_CALLBACK,
    CATEGORY_DELETE_CALLBACK,
)
from bots.freelance_bot.config.BotCommands import ADMIN_COMMANDS
from bots.freelance_bot.config.BotMessages import SETTINGS_MESSAGES
from bots.freelance_bot.database.SkillsRepository import SkillsRepository
from bots.freelance_bot.handlers.keyboards.CategoriesInlineKeyboard import (
    CategoriesInlineKeyboard,
)
from bots.freelance_bot.handlers.validators.CategoryValidator import CategoryValidator


TELEGRAM_MESSAGE_LIMIT = 3500


@dataclass
class CategoriesHandler(FeatureHandler):
    skills_repo: SkillsRepository
    validator: CategoryValidator = field(default_factory=CategoryValidator)
    inline_keyboard: CategoriesInlineKeyboard = field(init=False)

    def __post_init__(self) -> None:
        self.inline_keyboard = CategoriesInlineKeyboard.from_messages(self.messages)

    def set_handlers(
        self,
        *,
        reply: ReplyKeyboardHandlers,
        access_level: list,
        is_free_text: Callable[[Message], bool],
    ) -> None:
        @self.telebot.message_handler(
            commands=[ADMIN_COMMANDS.categories],
            access_level=access_level,
        )
        def categories_command(message: Message) -> None:
            self.show_menu(message.chat.id, user_id=message.from_user.id)

        @self.telebot.callback_query_handler(
            func=lambda call: call.data == CATEGORY_ADD_CALLBACK,
            access_level=access_level,
        )
        def add_category_callback(call: CallbackQuery) -> None:
            self.prompt_add(call)

        @self.telebot.callback_query_handler(
            func=lambda call: call.data == CATEGORY_DELETE_CALLBACK,
            access_level=access_level,
        )
        def delete_category_callback(call: CallbackQuery) -> None:
            self.prompt_delete(call)

        reply.on_reply_button(
            button_key=BOT_BUTTONS.categories,
            handler=lambda message: self.show_menu(
                message.chat.id, user_id=message.from_user.id
            ),
            access_level=access_level,
            action_name=BOT_BUTTONS.categories,
        )

        @self.telebot.message_handler(
            state=CategoryStates.category_add,
            content_types=["text"],
            access_level=access_level,
            func=is_free_text,
        )
        def save_category(message: Message, state) -> None:
            self.save_from_message(message, state)

        @self.telebot.message_handler(
            state=CategoryStates.category_delete,
            content_types=["text"],
            access_level=access_level,
            func=is_free_text,
        )
        def delete_category(message: Message, state) -> None:
            self.delete_from_message(message, state)

    def show_menu(self, chat_id: int, *, user_id: int | None = None) -> None:
        if user_id is not None:
            self.telebot.delete_state(user_id, chat_id)

        view = self.inline_keyboard.render_catalog(self.skills_repo.list_grouped())
        chunks = self._split_message(view.text)
        for chunk in chunks[:-1]:
            self.bot._send_message(
                chat_id=chat_id,
                messages=chunk,
                parse_mode=None,
            )
        self.bot._send_message(
            chat_id=chat_id,
            messages=chunks[-1],
            reply_markup=view.inline_keyboard,
            parse_mode=None,
        )

    def prompt_add(self, call: CallbackQuery) -> None:
        groups = self.skills_repo.list_grouped()
        if not groups:
            self.telebot.answer_callback_query(
                call.id,
                self.messages[SETTINGS_MESSAGES.categories_empty][0],
                show_alert=True,
            )
            return

        self.telebot.answer_callback_query(call.id, "")
        self._enter(
            call.from_user.id,
            call.message.chat.id,
            CategoryStates.category_add,
        )
        self.bot._send_message(
            chat_id=call.message.chat.id,
            messages=self.messages[SETTINGS_MESSAGES.category_add_prompt],
        )

    def prompt_delete(self, call: CallbackQuery) -> None:
        groups = self.skills_repo.list_grouped()
        if not groups:
            self.telebot.answer_callback_query(
                call.id,
                self.messages[SETTINGS_MESSAGES.category_delete_empty][0],
                show_alert=True,
            )
            return

        self.telebot.answer_callback_query(call.id, "")
        self._enter(
            call.from_user.id,
            call.message.chat.id,
            CategoryStates.category_delete,
        )
        self.bot._send_message(
            chat_id=call.message.chat.id,
            messages=self.messages[SETTINGS_MESSAGES.category_delete_prompt],
        )

    def save_from_message(self, message: Message, state=None) -> None:
        groups = self.skills_repo.list_grouped()
        indexes = self.validator.parse_catalog_indexes(message.text or "", groups)
        if indexes is None:
            self._retry(message, SETTINGS_MESSAGES.category_invalid)
            return

        changed = False
        for index in indexes:
            group = groups[index.group_index]
            if index.skill_index is None:
                if group.is_selected and all(skill.is_watched for skill in group.skills):
                    continue
                self.skills_repo.select_group(group.id)
                changed = True
                continue
            skill = group.skills[index.skill_index]
            if skill.is_watched and skill.is_selected:
                continue
            self.skills_repo.watch_skill(skill.id)
            changed = True

        if not changed:
            self._retry(message, SETTINGS_MESSAGES.category_duplicate)
            return

        self._leave(message, state)
        self.show_menu(message.chat.id)

    def delete_from_message(self, message: Message, state=None) -> None:
        groups = self.skills_repo.list_grouped()
        indexes = self.validator.parse_catalog_indexes(message.text or "", groups)
        if indexes is None:
            self._retry(message, SETTINGS_MESSAGES.category_delete_invalid)
            return

        for index in indexes:
            group = groups[index.group_index]
            if index.skill_index is None:
                self.skills_repo.unselect_group(group.id)
                continue
            skill = group.skills[index.skill_index]
            self.skills_repo.unwatch_skill(skill.id)

        self._leave(message, state)
        self.show_menu(message.chat.id)

    def _split_message(self, text: str) -> list[str]:
        if len(text) <= TELEGRAM_MESSAGE_LIMIT:
            return [text]

        chunks: list[str] = []
        current: list[str] = []
        current_length = 0
        for line in text.split("\n"):
            extra = len(line) + (1 if current else 0)
            if current and current_length + extra > TELEGRAM_MESSAGE_LIMIT:
                chunks.append("\n".join(current))
                current = [line]
                current_length = len(line)
                continue
            current.append(line)
            current_length += extra
        if current:
            chunks.append("\n".join(current))
        return chunks or [text]
