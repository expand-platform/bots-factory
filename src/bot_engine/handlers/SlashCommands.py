from dataclasses import dataclass, field
from typing import Callable, Optional, Union

# ? telebot
from telebot import TeleBot
from telebot.types import Message, CallbackQuery
from telebot.handler_backends import State
from telebot.states.sync.context import StateContext

# ? config
from bot_engine.config.BotConfig import BaseBotConfig

# ? data
from bot_engine.data.Users import ACCESS_LEVEL, USER_ACTIONS
from bot_engine.data.Database import DB_ACTIONS, MessagePosition
from bot_engine.data.Generator import *
# from bot_engine.data.States import STATE_VARIABLES

# ? engine
from bot_engine.bot.Bot import BaseBot
from bot_engine.database.TempStorage import STORAGE_VARIABLES, TEMP_STORAGE, TempStorage
from bot_engine.database.Database import BaseDatabase
from bot_engine.languages.Languages import Languages
from bot_engine.handlers.InlineKeyboard import InlineKeyboardHandlers

# ? plugins
from bot_engine.handlers.HandlerHelpers import HandlerHelpers
from bot_engine.plugins.helpers.SchedulerHelpers import SchedulerHelpers


@dataclass
class SlashCommandHanlders:
    """slash command handlers"""

    database: BaseDatabase
    languages: Languages
    bot: BaseBot
    bot_config: BaseBotConfig
    schedule_helpers: Optional[SchedulerHelpers] = None

    # ? private variables
    _bot: TeleBot = field(init=False)
    _messages: dict = field(init=False)
    _buttons: dict = field(init=False)
    _InlineKeyboard: InlineKeyboardHandlers = field(init=False)
    _Helpers: HandlerHelpers = field(init=False)
    _storage: TempStorage = field(init=False)

    def __post_init__(self):
        self._bot = self.bot._bot
        self._messages = self.languages.get_messages()
        self._buttons = self.languages.get_button_texts()

        self._Helpers = HandlerHelpers(
            _bot=self.bot,
            _database=self.database,
            bot_config=self.bot_config,
            schedule_helpers=self.schedule_helpers,
        )
        self._InlineKeyboard = InlineKeyboardHandlers(
            database=self.database,
            languages=self.languages,
            bot=self.bot,
            helpers=self._Helpers,
        )
        self._storage = TEMP_STORAGE

    def send_messages(
        self,
        messages: str | list[str],
        slash_command_name: str,
        access_level: list[str] = [
            ACCESS_LEVEL.USER,
            ACCESS_LEVEL.ADMIN,
            ACCESS_LEVEL.SUPER_ADMIN,
        ],
        link_preview_disabled: bool = False,
    ):
        """simple slash command with text"""

        @self._bot.message_handler(
            commands=[slash_command_name], access_level=access_level
        )
        def handle_slash_command(message: Message):
            self.bot._send_message(
                chat_id=message.chat.id,
                messages=messages,
                link_preview_disabled=link_preview_disabled,
            )
            self._Helpers.record_action(message, slash_command_name)

    def send_messages_with_db_data(
        self,
        command_name: str,
        messages: str | list[str],
        db_data: str,
        # ? optional
        access_level: list[str] = [
            ACCESS_LEVEL.USER,
            ACCESS_LEVEL.ADMIN,
            ACCESS_LEVEL.SUPER_ADMIN,
        ],
        link_preview_disabled: bool = False,
        database_message_position: str = MessagePosition.before,
        next_state: Optional[StateContext] = None,
    ):
        """simple slash command with text"""

        #! Скорее всего, придётся допиливать ещё и контроль position
        @self._bot.message_handler(commands=[command_name], access_level=access_level)
        def handle_start(message: Message):
            db_response = self._Helpers.get_data_from_db(
                requested_data=db_data, message=message
            )
            # db_messages, collected_data = self._Helpers.get_data_from_db(
            #     requested_data=db_data, message=message
            # )

            # print("🐍 collected_data",collected_data)
            # print("🐍 collected_messages",collected_messages)

            if db_response.data and not db_response.messages:
                # print("if collected_data and not collected_messages")
                self.bot._send_message(
                    chat_id=message.chat.id,
                    messages=messages,
                    format_variables=db_response.data,
                    link_preview_disabled=link_preview_disabled,
                )
                if next_state:
                    self._bot.set_state(
                        user_id=message.from_user.id,
                        chat_id=message.chat.id,
                        state=next_state,
                    )
                self._Helpers.record_action(message, command_name)
                return

            # ? when db also needs to send messages...
            if database_message_position == MessagePosition.before:
                # print("if MessagePosition.before")
                self.bot._send_message(
                    chat_id=message.chat.id,
                    messages=messages,
                    link_preview_disabled=link_preview_disabled,
                )
                self.bot._send_message(chat_id=message.chat.id, messages=db_response.messages)

            elif database_message_position == MessagePosition.after:
                # print("if MessagePosition.after")
                self.bot._send_message(chat_id=message.chat.id, messages=db_response.messages)
                self.bot._send_message(
                    chat_id=message.chat.id,
                    messages=messages,
                    link_preview_disabled=link_preview_disabled,
                )

            if next_state:
                self._bot.set_state(
                    user_id=message.from_user.id,
                    chat_id=message.chat.id,
                    state=next_state,
                )
            self._Helpers.record_action(message, command_name)

    def send_keyboard(
        self,
        slash_command_name: Optional[
            str
        ],  #! Может быть, может не быть (вторая/третья цепочка)
        messages: Optional[str | list[str]],
        button_texts: str | list[str],  # ? user names, days of the week..

        current_state: Optional[StateContext] = None,
        next_state: Optional[StateContext] = None,

        access_level: list[str] = [
            ACCESS_LEVEL.USER,
            ACCESS_LEVEL.ADMIN,
            ACCESS_LEVEL.SUPER_ADMIN,
        ],
        link_preview_disabled: bool = False,
    ):
        """send messages with attached keyboard to the last message"""
        callback_prefix = self._Helpers.get_callback_prefix_from_slash_command(
            slash_command_name
        )

        def handle_keyboard(message: Message, state: State):
            keyboard = self._InlineKeyboard.create_keyboard(
                button_texts, callback_prefix
            )
            self.bot._send_message(
                chat_id=message.chat.id,
                messages=messages,
                link_preview_disabled=link_preview_disabled,
                reply_markup=keyboard,
            )

            if next_state:
                self._bot.set_state(user_id=message.from_user.id, state=next_state)
                print("✅ next state set!")

            print(
                "user active state:", self._bot.get_state(user_id=message.from_user.id)
            )

            #! slash_command or keyboard pressed (add keyboard tracking support)
            self._Helpers.record_action(message, slash_command_name)

        # ? set both the keyboard handler and the callbackQuery hanldler (pressed buttons)
        self.register_handler(
            access_level=access_level,
            callback_method=handle_keyboard,
            # ? and one of these
            next_state=next_state,
            slash_command=slash_command_name,
        )


    def set_keyboard_listener(
        self,
        access_level: list[str],
        
        current_state: StateContext,
        next_state: Optional[StateContext] = None,
        
        db_action: Optional[str] = None,

        next_step_message: Optional[str] = None,
        
        next_message_with_keyboard: Optional[str] = None,
        next_keyboard_texts: Optional[list[str]] = None,
        slash_command_name: Optional[str] = None,

        db_success_message: Optional[str] = None,
        db_failed_message: Optional[str] = None,
        
        use_button_id: Optional[bool] = True
    ):
        def state_handler(call: CallbackQuery, state: StateContext):
            user_id = call.from_user.id
            self._bot.answer_callback_query(call.id, "")

            
            if use_button_id:
                button_id = self._Helpers.get_id_from_button(callack_data=call.data)
                self._storage.smart_save(user_id=call.from_user.id, db_action=db_action, button_id=button_id)
            else: 
                button_value = self._Helpers.get_value_from_button(callack_data=call.data)
                self._storage.smart_save(user_id=call.from_user.id, db_action=db_action, button_value=button_value)

            # ? save data for the next step
            if next_state:
                self._bot.set_state(
                    user_id=call.from_user.id,
                    chat_id=call.message.chat.id,
                    state=next_state,
                )

                if next_step_message and next_message_with_keyboard:
                    callback_prefix = self._Helpers.get_callback_prefix_from_slash_command(
                        slash_command=slash_command_name
                    )
                    keyboard = self._InlineKeyboard.create_keyboard(
                        button_texts=next_message_with_keyboard, callback_prefix=callback_prefix
                    )
                    self.bot._send_message(
                        chat_id=user_id,
                        messages=next_step_message,
                        reply_markup=keyboard,
                    )

                elif next_step_message and next_keyboard_texts:
                    callback_prefix = self._Helpers.get_callback_prefix_from_slash_command(
                        slash_command=slash_command_name
                    )
                    keyboard = self._InlineKeyboard.create_keyboard(
                        button_texts=next_keyboard_texts, callback_prefix=callback_prefix
                    )
                    self.bot._send_message(
                        chat_id=user_id,
                        messages=next_step_message,
                        reply_markup=keyboard,
                    )
                    
                elif next_step_message:
                    self.bot._send_message(
                        chat_id=user_id,
                        messages=next_step_message,
                    )
                    
                
            if db_action and not next_state:
                update_result = self._Helpers.perform_db_action(user_id=user_id, db_action=db_action)

                if update_result == 1 and db_success_message:
                    self.bot._send_message(
                        chat_id=call.message.chat.id,
                        messages=db_success_message,
                    )
                elif update_result == 0 and db_failed_message:
                    self.bot._send_message(chat_id=call.message.chat.id, messages=db_failed_message)
                
                self.finish_sequence(state=state)

        callback_filter = lambda call: True
        if slash_command_name:
            callback_prefix = self._Helpers.get_callback_prefix_from_slash_command(
                slash_command=slash_command_name
            )
            callback_filter = lambda call, prefix=callback_prefix: call.data.startswith(
                f"{prefix}-"
            )

        self.register_handler(
            type=USER_ACTIONS.INLINE_KEYBOARD,
            access_level=access_level,
            next_state=current_state,
            callback_method=state_handler,
            callback_filter=callback_filter,
        )

    def set_input_listener(
        self,
        access_level: list[str],
        
        current_state: StateContext,
        next_state: Optional[StateContext] = None,
        
        db_action: Optional[str] = None,
        
        next_step_message: Optional[str] = None,
        
        db_success_message: Optional[str] = None,
        db_failed_message: Optional[str] = None,
    ):
        def handle_text_input(message: Message, state: StateContext):
            user_input = message.text
            self._storage.smart_save(handler_type=USER_ACTIONS.TEXT_INPUT, user_id=message.from_user.id, db_action=db_action, input_text=user_input)

            """ handles next state & next message """
            if next_state:
                self._bot.set_state(
                    user_id=message.from_user.id,
                    chat_id=message.chat.id,
                    state=next_state,
                )

                if next_step_message:
                    self.bot._send_message(
                        chat_id=message.chat.id,
                        messages=next_step_message,
                    )


            # ? finishes the sequence
            elif db_action and not next_state:
                update_result = self._Helpers.perform_db_action(user_id=message.from_user.id, db_action=db_action)

                if update_result and db_success_message:
                    self.bot._send_message(
                        chat_id=message.chat.id,
                        messages=db_success_message,
                    )
                else:
                    self.bot._send_message(chat_id=message.chat.id, messages=db_failed_message)
                    
                self.finish_sequence(state=state)

        self.register_handler(
            type=USER_ACTIONS.TEXT_INPUT,
            access_level=access_level,
            next_state=current_state,
            callback_method=handle_text_input,
        )

    
    def register_handler(
        self,
        access_level: list[str],
        callback_method: Callable,
        type: str = USER_ACTIONS.SLASH_COMMAND,
        next_state: Optional[StateContext] = None,
        slash_command: Optional[str] = None,
        callback_filter: Optional[Callable[[CallbackQuery], bool]] = None,
    ):
        if type == USER_ACTIONS.SLASH_COMMAND:
            self.bot._bot.register_message_handler(
                callback=callback_method,
                commands=[slash_command],
                access_level=access_level,
            )

        if type == USER_ACTIONS.INLINE_KEYBOARD:
            self.bot._bot.register_callback_query_handler(
                callback=callback_method,
                func=callback_filter or (lambda call: True),
                state=next_state,
                access_level=access_level,
            )

        if type == USER_ACTIONS.TEXT_INPUT:
            self.bot._bot.register_message_handler(
                access_level=access_level,
                callback=callback_method,
                state=next_state,
            )
            
    def finish_sequence(self, state: StateContext):
        self._storage.clean_storage()
        state.delete()