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


class CommonHandlers(BotHandlers):
    """ creates dialogs for any access_level """

    def set_handlers(self, access_level=[AccessLevel.USER, AccessLevel.ADMIN, AccessLevel.SUPER_ADMIN]):
        #? /start
        self._SlashCommands.send_messages(
            slash_command_name=USER_COMMANDS.start,
            access_level=access_level,
            messages=self._messages[USER_COMMANDS.start],
        )
        #? /info
        #! send message with API data / external data
        # self._SlashCommands.send_messages_with_db_data(
        #     slash_command_name=USER_COMMANDS.info,
        #     access_level=access_level,
        #     messages=self._messages[USER_COMMANDS.info],
            
        # )
        
        



        
      

       