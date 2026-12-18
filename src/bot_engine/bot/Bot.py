from typing import Optional, Union
from dataclasses import dataclass, field
from abc import ABC, abstractmethod


from telebot import TeleBot
from telebot.types import InlineKeyboardMarkup
from telebot.states.sync.middleware import StateMiddleware
from telebot.custom_filters import StateFilter, IsDigitFilter, TextMatchFilter

#? bot engine
from bot_engine.database.Database import BaseDatabase
from bot_engine.bot.Filters import BaseAccessLevelFilter
from bot_engine.config.BotConfig import BaseBotConfig
from bot_engine.languages.Languages import Languages

#? const / enums
from bot_engine.data.Bot import * 


@dataclass
class BaseBot(ABC):
    """Abstract base class for all bots."""

    _database: BaseDatabase
    languages: Languages
    bot_config: BaseBotConfig 
    _bot: TeleBot = field(init=False)


    def __post_init__(self):
        self._bot = TeleBot(token=self.bot_config.bot_token, use_class_middlewares=True)


    def start(self) -> TeleBot:
        if self._bot:
            self.set_middleware()
            try:
                self.tell_super_admin(["Начинаю работу...", "/start"])
            except Exception as error:
                print(f"🔴 Could not notify super admin on start: {error}")

        bot_username = self.get_bot_data("username")
        print(f"🟢 Бот @{bot_username} подключён! Нажми /start для начала")

        self._bot.infinity_polling(
            timeout=5,
            skip_pending=True,
            long_polling_timeout=20,
            restart_on_change=(self.bot_config.environment in ["testing", "development"]),
        )

        return self._bot


    def disconnect(self) -> None:
        self._bot.stop_bot()
        print("бот выключен ❌")


    def get_bot_data(self, requested_data: str) -> str:
        all_bot_info = self._bot.get_me()
        return getattr(all_bot_info, requested_data)


    @abstractmethod
    def set_middleware(self) -> None:
        """Set middleware for the bot."""
        pass
        
        #! Leftovers for other bots backward compatibility
        # self._bot.add_custom_filter(StateFilter(self._bot))
        # self._bot.add_custom_filter(IsDigitFilter())
        # self._bot.add_custom_filter(TextMatchFilter())
        # self._bot.add_custom_filter(BaseAccessLevelFilter(self._database, self.languages))

        # self._bot.setup_middleware(StateMiddleware(self._bot))


    def tell_admins(self, messages: Union[str, list[str]]):
        for admin_id in self.bot_config.admin_ids:
            self._send_message(chat_id=admin_id, messages=messages)


    def tell_super_admin(self, messages: str | list[str]):
        self._send_message(chat_id=self.bot_config.super_admin_id, messages=messages)


    def _send_message(
        self,
        chat_id: int,
        messages: Union[str, list[str]],
        format_variables: Optional[Union[str, int, list, dict]] = None,
        reply_markup: Optional[InlineKeyboardMarkup] = None,
        parse_mode=ParseMode.MARKDOWN,
        link_preview_disabled: Optional[bool] = False,
    ):
        """Sends one or multiple messages with optional formatting"""

        if isinstance(messages, str):
            messages = [messages]
        # print("🐍 messages" ,messages)

        if isinstance(format_variables, (str, int)):
            format_variables = [format_variables]

        for i, message in enumerate(messages):
            if isinstance(format_variables, dict):
                var = format_variables
            elif format_variables and i < len(format_variables):
                var = format_variables[i]
            else:
                var = None

            if var is not None:
                try:
                    if isinstance(var, dict):
                        text = message.format(**var)
                    else:
                        text = message.format(var)
                except Exception as e:
                    print(f"❌ Ошибка форматирования сообщения: {e}")
                    text = message
            else:
                text = message

            if not str(text).strip():
                continue

            self._bot.send_message(
                chat_id=chat_id,
                text=text,
                parse_mode=parse_mode,
                reply_markup=reply_markup,
                disable_web_page_preview=link_preview_disabled,
            )
        
