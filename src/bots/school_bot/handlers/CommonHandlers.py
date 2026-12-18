# ? bot engine
from bot_engine.data.Database import DB_DATA
from bot_engine.data.Database import DB_ACTIONS, MessagePosition
from bot_engine.data.Users import AccessLevel
from bot_engine.data.Generator import *

# ? constants
from bots.school_bot.config.BotCommands import USER_COMMANDS
from bot_engine.languages.Locale import MessagePrefix

# ? enums
from bots.school_bot.handlers.BotHandlers import BotHandlers


class CommonHandlers(BotHandlers):
    """creates dialogs for any access_level"""

    def set_handlers(
        self,
        access_level=[AccessLevel.USER, AccessLevel.ADMIN, AccessLevel.SUPER_ADMIN],
    ):

        # ? /start
        self._SlashCommands.send_messages_with_db_data(
            command_name=USER_COMMANDS.start,
            access_level=access_level,
            messages=self._messages[USER_COMMANDS.start],
            db_data=DB_DATA.first_name,
        )

        # ? /schedule
        self._SlashCommands.send_messages_with_db_data(  #! position db after message
            command_name=USER_COMMANDS.schedule,
            access_level=access_level,
            messages=self._messages[USER_COMMANDS.schedule],
            db_data=DB_DATA.schedule,
            database_message_position=MessagePosition.after,
        )


        # ? /card
        self._SlashCommands.send_messages(
            slash_command_name=USER_COMMANDS.card,
            access_level=access_level,
            messages=self._messages[USER_COMMANDS.card],
        )

        # ? /payment
        self._SlashCommands.send_messages_with_db_data(
            command_name=USER_COMMANDS.payment,
            access_level=[AccessLevel.USER, AccessLevel.ADMIN],
            messages=self._messages[USER_COMMANDS.payment],
            db_data=DB_DATA.payment,
        )

        # ? /plan
        self._SlashCommands.send_messages_with_db_data(
            command_name=USER_COMMANDS.plan,
            access_level=[AccessLevel.USER],
            messages=self._messages[USER_COMMANDS.plan + MessagePrefix.sequence_start],
            db_data=DB_DATA.plans,
        )

        # ? /version
        self._SlashCommands.send_messages_with_db_data(
            command_name=USER_COMMANDS.version,
            access_level=access_level,
            messages=self._messages[USER_COMMANDS.version],
            db_data=DB_DATA.versions,
        )

        
