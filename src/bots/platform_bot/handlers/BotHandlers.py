from dataclasses import dataclass, field
from typing import Any, Callable, ClassVar, Optional, Union

from telebot import TeleBot
from telebot.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
)
from telebot.states.sync.context import StateContext

from binance import Client

# ? bot engine
from bot_engine.api.BinanceAPI import BinanceAPI
from bot_engine.bot.Bot import BaseBot
from bot_engine.handlers.Handlers import Handlers
from bot_engine.users.User import NewUser
from bot_engine.database.MongoDB import MongoDB
from bot_engine.bot.Bot import BaseBot
from bot_engine.database.Cache import Cache
from bot_engine.database.Database import BaseDatabase
from bot_engine.languages.Languages import Languages

# ? const / enums
from bot_engine.data.Bot import *
from bot_engine.data.Users import *
from bot_engine.data.Generator import *

#? own
from bot_engine.config.BotConfig import BaseBotConfig
from bots.platform_bot.config.BotCommands import BOT_COMMANDS



@dataclass
class BotHandlers(Handlers):
    """ custom handlers using Handler logic """
    pass