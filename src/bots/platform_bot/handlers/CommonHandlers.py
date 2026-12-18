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
from bots.platform_bot.config.BotCommands import BOT_COMMANDS
from bots.platform_bot.config.BotButtons import BOT_BUTTONS

#? enums
from bots.platform_bot.handlers.BotHandlers import BotHandlers


class CommonHandlers(BotHandlers):
    """ creates dialogs for any access_level """

    def set_handlers(self, access_level=[AccessLevel.USER, AccessLevel.ADMIN, AccessLevel.SUPER_ADMIN]):
        
        #? /start
        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.start,
            messages=self._messages[BOT_COMMANDS.start],
            access_level=access_level,
        )
        
        #? /prices
        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.prices,
            messages=self._messages[BOT_COMMANDS.prices],
            access_level=access_level,
        )

        #? /ask
        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.ask,
            messages=self._messages[BOT_COMMANDS.ask],
            access_level=access_level,
        )

        #? /about
        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.about,
            messages=self._messages[BOT_COMMANDS.about],
            access_level=access_level,
        )
        
        #? /help
        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.help,
            messages=self._messages[BOT_COMMANDS.help],
            access_level=access_level,
        )



        



        
      

       