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
from bot_engine.data.Users import AccessLevel
from bot_engine.data.Generator import *

# ? constants
from bots.referral_bot.config.BotCommands import BOT_COMMANDS
from bots.referral_bot.config.BotButtons import BOT_BUTTONS

# ? enums
from bots.referral_bot.handlers.BotHandlers import BotHandlers


class CommonHandlers(BotHandlers):
    """creates dialogs for any access_level"""

    def set_handlers(
        self,
        access_level=[AccessLevel.USER, AccessLevel.ADMIN, AccessLevel.SUPER_ADMIN],
    ):
        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.start,
            access_level=access_level,
            messages=self._messages[BOT_COMMANDS.start],
            link_preview_disabled=True,
        )

        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.conditions,
            access_level=access_level,
            messages=self._messages[BOT_COMMANDS.conditions],
            link_preview_disabled=True,
        )

        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.levels,
            access_level=access_level,
            messages=self._messages[BOT_COMMANDS.levels],
            link_preview_disabled=True,
        )

        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.facts,
            access_level=access_level,
            messages=self._messages[BOT_COMMANDS.facts],
            link_preview_disabled=True,
        )
        
        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.strategy,
            access_level=access_level,
            messages=self._messages[BOT_COMMANDS.strategy],
            link_preview_disabled=True,
        )

        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.info,
            access_level=access_level,
            messages=self._messages[BOT_COMMANDS.info],
            link_preview_disabled=True,
        )
        
        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.faq,
            access_level=access_level,
            messages=self._messages[BOT_COMMANDS.faq],
            link_preview_disabled=True,
        )
