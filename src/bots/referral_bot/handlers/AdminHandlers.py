from telebot import TeleBot
from telebot.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
)

from bot_engine.api.ApiClients import API_CLIENTS

# ? bot engine
from bot_engine.handlers.Handlers import Handlers
from bot_engine.data.Generator import *
from bot_engine.data.Users import AccessLevel
from bot_engine.data.Database import DB_DATA

# ? constants
from bots.referral_bot.config.BotCommands import BOT_COMMANDS
from bots.referral_bot.config.BotButtons import BOT_BUTTONS

# ? enums
from bots.referral_bot.handlers.BotHandlers import BotHandlers

#! Статистика по юзерам:

# ? Общая
#! 1. Всего пользователей в боте:

# ? 7 дней
#! 1. Регистраций за неделю:
#! 2. Активных за неделю:

# ? 28 дней
#! 1. Регистраций за месяц:
#! 2. Активных за месяц:


class AdminHandlers(BotHandlers):
    """creates user dialogs"""

    def set_handlers(
        self,
        access_level=[AccessLevel.SUPER_ADMIN],
    ):
        self._SlashCommands.send_messages_with_db_data(
            command_name=BOT_COMMANDS.stats,
            access_level=access_level,
            messages=self._messages[BOT_COMMANDS.stats],
            db_data=DB_DATA.users_stats,
        )
