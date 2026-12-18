from telebot import TeleBot
from telebot.types import (
    Message,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
)

from bot_engine.api.ApiClients import API_CLIENTS

# ? bot engine
from bot_engine.data.Database import DB_ACTIONS
from bot_engine.handlers.Handlers import Handlers
from bot_engine.data.Users import AccessLevel
from bot_engine.data.Generator import *

# ? constants
from bots.reviews_bot.config.BotCommands import BOT_COMMANDS
from bots.reviews_bot.config.BotButtons import BOT_BUTTONS

# ? enums
from bots.reviews_bot.handlers.BotHandlers import BotHandlers


class CommonHandlers(BotHandlers):
    """creates dialogs for any access_level"""

    def set_handlers(
        self,
        access_level=[AccessLevel.USER, AccessLevel.ADMIN, AccessLevel.SUPER_ADMIN],
    ):

        self._SlashCommands.send_keyboard(
            slash_command_name=BOT_COMMANDS.start,
            button_texts=self._messages[BOT_COMMANDS.start],
            access_level=access_level,
            messages=self._messages[BOT_COMMANDS.start],
            reply_messages=self._button_texts[BOT_COMMANDS.start],
            database_action=DB_ACTIONS.save_language,
        )

        self._SlashCommands.send_messages(
            slash_command_name=BOT_COMMANDS.greeting,
            access_level=access_level,
            messages=self._messages[BOT_COMMANDS.greeting],
            link_preview_disabled=True,
        )

        # self.simple_slash_command(
        #     command=BOT_COMMANDS.conditions,
        #     access_level=access_level,
        #     messages=self._messages[BOT_COMMANDS.conditions],
        #     link_preview_disabled=True,
        # )

        # self.simple_slash_command(
        #     command=BOT_COMMANDS.levels,
        #     access_level=access_level,
        #     messages=self._messages[BOT_COMMANDS.levels],
        #     link_preview_disabled=True,
        # )

        # self.simple_slash_command(
        #     command=BOT_COMMANDS.facts,
        #     access_level=access_level,
        #     messages=self._messages[BOT_COMMANDS.facts],
        #     link_preview_disabled=True,
        # )

        # self.simple_slash_command(
        #     command=BOT_COMMANDS.strategy,
        #     access_level=access_level,
        #     messages=self._messages[BOT_COMMANDS.strategy],
        #     link_preview_disabled=True,
        # )

        # self.simple_slash_command(
        #     command=BOT_COMMANDS.info,
        #     access_level=access_level,
        #     messages=self._messages[BOT_COMMANDS.info],
        #     link_preview_disabled=True,
        # )

        # self.simple_slash_command(
        #     command=BOT_COMMANDS.faq,
        #     access_level=access_level,
        #     messages=self._messages[BOT_COMMANDS.faq],
        #     link_preview_disabled=True,
        # )
