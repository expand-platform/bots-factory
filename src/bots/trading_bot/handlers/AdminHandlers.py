from telebot import TeleBot
from telebot.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
)

from bot_engine.api.ApiClients import API_CLIENTS

#? bot engine
from bot_engine.handlers.Handlers import Handlers
from bot_engine.data.Users import AccessLevel
from bot_engine.data.Generator import *

#? constants
from bots.trading_bot.config.commands import USER_COMMANDS
from bots.trading_bot.config.buttons import BOT_BUTTONS

#? enums
from bots.trading_bot.config.CallbackProperties import CallbackProperties
from bots.trading_bot.handlers.BotHandlers import BotHandlers


class AdminHandlers(BotHandlers):
    """ creates user dialogs """

    def set_handlers(self, access_level=[AccessLevel.ADMIN, AccessLevel.SUPER_ADMIN]):
        pass

        
        



        
      

       