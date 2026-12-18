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
from bots.reviews_bot.config.BotCommands import BOT_COMMANDS
from bots.reviews_bot.config.BotButtons import BOT_BUTTONS

# ? enums
from bots.reviews_bot.handlers.BotHandlers import BotHandlers


class AdminHandlers(BotHandlers):
    """creates user dialogs"""

    def set_handlers(
        self,
        access_level=[AccessLevel.SUPER_ADMIN],
    ):
        pass
        # self.slash_command_with_db_data(
        #     command=BOT_COMMANDS.stats,
        #     access_level=access_level,
        #     messages=self._messages[BOT_COMMANDS.stats],
        #     db_data=DB_DATA.stats,
        # )
