from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Iterator

from telebot.types import CallbackQuery, Message

from bot_engine.bot.Bot import BaseBot
from bot_engine.bot.Errors import Markdown
from bot_engine.data.Database import DB_ACTIONS
from bot_engine.data.States import BotStates
from bot_engine.data.Users import USER_ACTIONS, AccessLevel
from bot_engine.database.Database import BaseDatabase
from bot_engine.database.TempStorage import STORAGE_VARIABLES, TEMP_STORAGE
from bot_engine.handlers.HandlerHelpers import HandlerHelpers as EngineHandlerHelpers
from bot_engine.database.VersionManager import VersionManager
from bot_engine.handlers.SlashCommands import SlashCommandHanlders
from bot_engine.languages.Locale import MessagePrefix
from bot_engine.users.User import Student
from bots.school_bot.keyboards.InlineKeyboard import InlineKeyboardBuilder
from bots.school_bot.config.BotButtons import BOT_BUTTONS
from bots.school_bot.config.BotCommands import ADMIN_COMMANDS
from bots.school_bot.bot.ButtonPrefixes import BUTTON_CALLBACK_PREFIXES

if TYPE_CHECKING:
    from bots.school_bot.handlers.AdminHandlers import AdminHandlers


@dataclass
class AdminHandlerHelpers:
    bot: BaseBot
    database: BaseDatabase
    messages: dict
    button_texts: dict
    helpers: EngineHandlerHelpers
    slash_commands: SlashCommandHanlders
    inline_keyboard: InlineKeyboardBuilder = field(default_factory=InlineKeyboardBuilder)

    @classmethod
    def from_handlers(cls, handlers: "AdminHandlers") -> "AdminHandlerHelpers":
        return cls(
            bot=handlers.bot,
            database=handlers.database,
            messages=handlers._messages,
            button_texts=handlers._button_texts,
            helpers=handlers._Helpers,
            slash_commands=handlers._SlashCommands,
        )

    @property
    def _telebot(self):
        return self.bot._bot

    def _plan_message(self, key: str) -> str | list[str]:
        return self.messages[ADMIN_COMMANDS.plan + key]

    def _send_plan_message(self, chat_id: int, key: str) -> None:
        self.bot._send_message(chat_id=chat_id, messages=self._plan_message(key))

    def _empty_plan_label(self) -> str:
        empty_plan = self._plan_message("_empty")
        return empty_plan[0] if isinstance(empty_plan, list) else empty_plan

    def _student_users(self) -> Iterator[Student]:
        for user in self.database.get_users():
            if user.access_level == AccessLevel.USER:
                yield user

    def _answer_callback(self, call: CallbackQuery) -> None:
        self._telebot.answer_callback_query(call.id, "")

    def _notify_and_refresh(self, chat_id: int, status_key: str) -> None:
        self._send_plan_message(chat_id, status_key)
        self.send_plan_list(chat_id)

    def send_plan_list(self, chat_id: int) -> None:
        plan_buttons = self.button_texts[BOT_BUTTONS.plan_actions]
        empty_plan = self._empty_plan_label()

        self._send_plan_message(chat_id, MessagePrefix.sequence_start)

        for user in self._student_users():
            display_name = user.real_name or user.first_name
            plan_text = getattr(user, "plan", "") or empty_plan
            keyboard = self.inline_keyboard.create_plan_kb(
                user_id=user.user_id,
                button_texts=plan_buttons,
            )
            self.bot._send_message(
                chat_id=chat_id,
                messages=[
                    f"*{Markdown.escape_markdown(display_name)}*\n\n{plan_text}"
                ],
                reply_markup=keyboard,
            )

    def register_plan_handlers(self, access_level: list[str]) -> None:
        @self._telebot.message_handler(
            commands=[ADMIN_COMMANDS.plan], access_level=access_level
        )
        def handle_plan(message: Message, state):
            self.slash_commands.finish_sequence(state=state)
            self.send_plan_list(chat_id=message.chat.id)
            self.helpers.record_action(message, ADMIN_COMMANDS.plan)

        @self._telebot.callback_query_handler(
            func=lambda call: call.data.startswith(
                BUTTON_CALLBACK_PREFIXES.plan_clear
            ),
            access_level=access_level,
        )
        def handle_plan_clear(call: CallbackQuery, state):
            self._handle_plan_clear(call, state)

        @self._telebot.callback_query_handler(
            func=lambda call: call.data.startswith(
                BUTTON_CALLBACK_PREFIXES.plan_update
            ),
            access_level=access_level,
        )
        def handle_plan_update(call: CallbackQuery, state):
            self._handle_plan_update(call, state)

        @self._telebot.message_handler(
            state=BotStates.plan_edit_input,
            access_level=access_level,
        )
        def handle_plan_input(message: Message, state):
            self._handle_plan_input(message, state)

    def _handle_plan_clear(self, call: CallbackQuery, state) -> None:
        self._answer_callback(call)
        self.slash_commands.finish_sequence(state=state)
        target_user_id = int(
            call.data.removeprefix(BUTTON_CALLBACK_PREFIXES.plan_clear)
        )

        if self.helpers.clear_user_plan(target_user_id):
            self._notify_and_refresh(call.from_user.id, "_cleared")
        else:
            self._send_plan_message(call.from_user.id, MessagePrefix.failed)

    def _handle_plan_update(self, call: CallbackQuery, state) -> None:
        self._answer_callback(call)
        target_user_id = int(
            call.data.removeprefix(BUTTON_CALLBACK_PREFIXES.plan_update)
        )

        self.slash_commands.finish_sequence(state=state)
        TEMP_STORAGE.save_to_dict(
            user_id=call.from_user.id,
            key=STORAGE_VARIABLES.user_id,
            value=target_user_id,
        )

        chat_id = call.from_user.id
        existing_plan = self.helpers.get_user_plan(target_user_id)
        if existing_plan:
            self.bot._send_message(chat_id=chat_id, messages=[existing_plan])
            self._send_plan_message(chat_id, "_edit")
        else:
            self._send_plan_message(chat_id, "_new")

        self._telebot.set_state(
            user_id=call.from_user.id,
            chat_id=call.message.chat.id,
            state=BotStates.plan_edit_input,
        )

    def _handle_plan_input(self, message: Message, state) -> None:
        TEMP_STORAGE.smart_save(
            user_id=message.from_user.id,
            db_action=DB_ACTIONS.update_plan,
            input_text=message.text,
            handler_type=USER_ACTIONS.TEXT_INPUT,
        )
        update_result = self.helpers.perform_db_action(
            user_id=message.from_user.id,
            db_action=DB_ACTIONS.update_plan,
        )

        if update_result:
            self._notify_and_refresh(message.chat.id, MessagePrefix.success)
        else:
            self._send_plan_message(message.chat.id, MessagePrefix.failed)

        self.slash_commands.finish_sequence(state=state)

    def _nv_message(self, key: str) -> str | list[str]:
        return self.messages[ADMIN_COMMANDS.nv + key]

    def _send_nv_message(self, chat_id: int, key: str) -> None:
        self.bot._send_message(chat_id=chat_id, messages=self._nv_message(key))

    def register_nv_handlers(self, access_level: list[str]) -> None:
        @self._telebot.message_handler(
            state=BotStates.nv_version_number,
            access_level=access_level,
        )
        def handle_nv_version_number(message: Message, state):
            version_text = message.text.strip()
            if not VersionManager.is_valid_version_number(version_text):
                self._send_nv_message(message.chat.id, "_invalid_number")
                return

            TEMP_STORAGE.smart_save(
                user_id=message.from_user.id,
                db_action=DB_ACTIONS.save_version_number,
                input_text=version_text,
                handler_type=USER_ACTIONS.TEXT_INPUT,
            )
            self._telebot.set_state(
                user_id=message.from_user.id,
                chat_id=message.chat.id,
                state=BotStates.nv_changelog,
            )
            self._send_nv_message(message.chat.id, "_prompt_changelog")

        self.slash_commands.set_input_listener(
            access_level=access_level,
            current_state=BotStates.nv_changelog,
            db_action=DB_ACTIONS.update_version,
            db_success_message=self.messages[
                ADMIN_COMMANDS.nv + MessagePrefix.success
            ],
            db_failed_message=self.messages[ADMIN_COMMANDS.nv + MessagePrefix.failed],
        )
