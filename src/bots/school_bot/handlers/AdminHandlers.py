# ? bot engine
from bot_engine.data.Users import AccessLevel

# ? data
from bot_engine.data.Database import DB_ACTIONS, DB_DATA
from bot_engine.data.States import BotStates

# ? current bot classes and settings
from bot_engine.languages.Locale import MessagePrefix
from bots.school_bot.config.BotButtons import BOT_BUTTONS
from bots.school_bot.config.BotCommands import ADMIN_COMMANDS
from bots.school_bot.handlers.BotHandlers import BotHandlers
from bots.school_bot.handlers.helpers.AdminHandlerHelpers import AdminHandlerHelpers


class AdminHandlers(BotHandlers):
    """creates user dialogs"""

    def set_handlers(self, access_level=[AccessLevel.ADMIN, AccessLevel.SUPER_ADMIN]):
        super_admin_only = [AccessLevel.SUPER_ADMIN]
        admin_helpers = AdminHandlerHelpers.from_handlers(self)

        """ PAYMENT """
        # ? /ps
        self._SlashCommands.send_messages_with_db_data(
            command_name=ADMIN_COMMANDS.ps,
            access_level=access_level,
            messages=self._messages[ADMIN_COMMANDS.ps],
            db_data=DB_DATA.payment_stats,
        )

        """ SCHEDULE """

        # ? /nv
        self._SlashCommands.send_messages_with_db_data(
            command_name=ADMIN_COMMANDS.nv,
            access_level=access_level,
            messages=(
                self._messages[ADMIN_COMMANDS.nv]
                + self._messages[ADMIN_COMMANDS.nv + "_latest"]
            ),
            db_data=DB_DATA.nv_prompt,
            next_state=BotStates.nv_version_number,
        )
        admin_helpers.register_nv_handlers(access_level=access_level)

        # ? /us
        self._SlashCommands.send_keyboard(
            slash_command_name=ADMIN_COMMANDS.us,
            access_level=access_level,
            messages=self._messages[ADMIN_COMMANDS.us],
            button_texts=self._button_texts[BOT_BUTTONS.days_of_the_week],
            next_state=BotStates.us_save_day_id,
        )
        self._SlashCommands.set_keyboard_listener(
            access_level=access_level,
            current_state=BotStates.us_save_day_id,
            next_state=BotStates.us_schedule_saved,
            db_action=DB_ACTIONS.update_schedule,
            next_step_message=self._messages[ADMIN_COMMANDS.us + "_new_schedule"],
            slash_command_name=ADMIN_COMMANDS.us,
        )
        self._SlashCommands.set_input_listener(
            access_level=access_level,
            current_state=BotStates.us_schedule_saved,
            db_action=DB_ACTIONS.update_schedule,
            db_success_message=self._messages[
                ADMIN_COMMANDS.us + MessagePrefix.success
            ],
            db_failed_message=self._messages[ADMIN_COMMANDS.us + MessagePrefix.failed],
        )

        # ? /cs
        self._SlashCommands.send_keyboard(
            slash_command_name=ADMIN_COMMANDS.cs,
            access_level=access_level,
            messages=self._messages[ADMIN_COMMANDS.cs],
            button_texts=self._button_texts[BOT_BUTTONS.days_of_the_week],
            next_state=BotStates.cs_save_day_id,
        )
        self._SlashCommands.set_keyboard_listener(
            access_level=access_level,
            current_state=BotStates.cs_save_day_id,
            db_action=DB_ACTIONS.clean_schedule,
            db_success_message=self._messages[ADMIN_COMMANDS.cs + MessagePrefix.success],
            db_failed_message=self._messages[ADMIN_COMMANDS.cs + MessagePrefix.failed],
            slash_command_name=ADMIN_COMMANDS.cs,
        )

        """ USERS """
        # ? /uu
        self._SlashCommands.send_keyboard(
            slash_command_name=ADMIN_COMMANDS.uu,
            access_level=access_level,
            messages=self._messages[ADMIN_COMMANDS.uu + MessagePrefix.sequence_start],
            button_texts=DB_DATA.user_list,
            next_state=BotStates.uu_select_user,
        )
        self._SlashCommands.set_keyboard_listener(
            access_level=access_level,
            current_state=BotStates.uu_select_user,
            next_state=BotStates.uu_select_property,
            next_step_message=self._messages[ADMIN_COMMANDS.uu + "_select_key"],
            db_action=DB_ACTIONS.update_user,
            slash_command_name=ADMIN_COMMANDS.uu,
            next_message_with_keyboard=DB_DATA.user_properties,
        )
        self._SlashCommands.set_keyboard_listener(
            access_level=access_level,
            current_state=BotStates.uu_select_property,
            next_state=BotStates.uu_type_new_value,
            db_action=DB_ACTIONS.update_user,
            next_step_message=self._messages[
                ADMIN_COMMANDS.uu + MessagePrefix.type_new_value
            ],
            use_button_id=False,
            slash_command_name=ADMIN_COMMANDS.uu,
        )
        self._SlashCommands.set_input_listener(
            access_level=access_level,
            current_state=BotStates.uu_type_new_value,
            db_action=DB_ACTIONS.update_user,
            db_success_message=self._messages[
                ADMIN_COMMANDS.uu + MessagePrefix.success
            ],
            db_failed_message=self._messages[ADMIN_COMMANDS.uu + MessagePrefix.failed],
        )

        # ? /payment
        self._SlashCommands.send_keyboard(
            slash_command_name=ADMIN_COMMANDS.payment,
            access_level=access_level,
            messages=self._messages[
                ADMIN_COMMANDS.payment + MessagePrefix.sequence_start
            ],
            button_texts=DB_DATA.user_payment_status,
            next_state=BotStates.see_payment_status,
        )
        self._SlashCommands.set_keyboard_listener(
            access_level=access_level,
            current_state=BotStates.see_payment_status,
            db_action=DB_ACTIONS.update_payment_status,
            db_success_message=self._messages[
                ADMIN_COMMANDS.payment + MessagePrefix.success
            ],
            db_failed_message=self._messages[
                ADMIN_COMMANDS.payment + MessagePrefix.failed
            ],
            slash_command_name=ADMIN_COMMANDS.payment,
        )

        # ? /ru (super admin only)
        self._SlashCommands.send_keyboard(
            slash_command_name=ADMIN_COMMANDS.ru,
            access_level=super_admin_only,
            messages=self._messages[ADMIN_COMMANDS.ru + MessagePrefix.sequence_start],
            button_texts=DB_DATA.user_remove_list,
            next_state=BotStates.ru_select_user,
        )
        self._SlashCommands.set_keyboard_listener(
            access_level=super_admin_only,
            current_state=BotStates.ru_select_user,
            next_state=BotStates.ru_confirm,
            db_action=DB_ACTIONS.select_remove_user,
            next_step_message=self._messages[ADMIN_COMMANDS.ru + "_confirm"],
            next_keyboard_texts=self._button_texts[BOT_BUTTONS.confirm],
            slash_command_name=ADMIN_COMMANDS.ru,
        )
        self._SlashCommands.set_keyboard_listener(
            access_level=super_admin_only,
            current_state=BotStates.ru_confirm,
            db_action=DB_ACTIONS.remove_user,
            db_success_message=self._messages[ADMIN_COMMANDS.ru + MessagePrefix.success],
            db_failed_message=self._messages[ADMIN_COMMANDS.ru + MessagePrefix.failed],
            use_button_id=False,
            slash_command_name=ADMIN_COMMANDS.ru,
        )

        # ? /plan
        admin_helpers.register_plan_handlers(access_level=access_level)
