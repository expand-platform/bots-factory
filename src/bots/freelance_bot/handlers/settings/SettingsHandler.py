from collections.abc import Callable
from dataclasses import dataclass, field

from telebot.types import Message

from bot_engine.handlers.FeatureHandler import FeatureHandler
from bot_engine.handlers.ReplyKeyboard import ReplyKeyboardHandlers
from bots.freelance_bot.bot.states.SettingsStates import SettingsStates
from bots.freelance_bot.config.BotButtons import BOT_BUTTONS
from bots.freelance_bot.config.BotCommands import ADMIN_COMMANDS
from bots.freelance_bot.config.BotMessages import SETTINGS_MESSAGES
from bots.freelance_bot.config.Settings import USE_TITLE_FILTER, BotSettings
from bots.freelance_bot.database.SettingsRepository import SettingsRepository
from bots.freelance_bot.handlers.keyboards.SettingsReplyKeyboard import (
    SettingsReplyKeyboard,
)
from bots.freelance_bot.handlers.validators.SettingsValidator import SettingsValidator
from bots.freelance_bot.projects.ProjectFormatter import ProjectFormatter
from bots.freelance_bot.scheduler.BotScheduler import BotScheduler
from bots.freelance_bot.scanner.ScanManager import ScanManager


@dataclass
class SettingsHandler(FeatureHandler):
    settings_repo: SettingsRepository
    scheduler: BotScheduler
    scan_manager: ScanManager
    reply_keyboard: SettingsReplyKeyboard
    validator: SettingsValidator = field(default_factory=SettingsValidator)

    def set_handlers(
        self,
        *,
        reply: ReplyKeyboardHandlers,
        access_level: list,
        is_free_text: Callable[[Message], bool],
    ) -> None:
        @self.telebot.message_handler(
            commands=[ADMIN_COMMANDS.settings],
            access_level=access_level,
        )
        def settings_overview(message: Message) -> None:
            self.show_overview(message)

        reply.on_reply_button(
            button_key=BOT_BUTTONS.auto_scan,
            handler=self.toggle_auto_scan,
            access_level=access_level,
            action_name=BOT_BUTTONS.auto_scan,
        )
        reply.on_reply_button(
            button_key=BOT_BUTTONS.work_hours,
            handler=self.prompt_work_hours,
            access_level=access_level,
            action_name=BOT_BUTTONS.work_hours,
        )
        reply.on_reply_button(
            button_key=BOT_BUTTONS.poll_interval,
            handler=self.prompt_poll_interval,
            access_level=access_level,
            action_name=BOT_BUTTONS.poll_interval,
        )

        @self.telebot.message_handler(
            state=SettingsStates.poll_interval,
            content_types=["text"],
            access_level=access_level,
            func=is_free_text,
        )
        def save_poll_interval(message: Message, state) -> None:
            self.save_poll_interval(message, state)

        @self.telebot.message_handler(
            state=SettingsStates.work_hours,
            content_types=["text"],
            access_level=access_level,
            func=is_free_text,
        )
        def save_work_hours(message: Message, state) -> None:
            self.save_work_hours(message, state)

    def show_overview(self, message: Message) -> None:
        self.telebot.delete_state(message.from_user.id, message.chat.id)
        settings = self.settings_repo.get()
        on = self.messages[SETTINGS_MESSAGES.filter_on][0]
        off = self.messages[SETTINGS_MESSAGES.filter_off][0]
        none = self.messages[SETTINGS_MESSAGES.overview_none][0]
        self.bot._send_message(
            chat_id=message.chat.id,
            messages=self.messages[SETTINGS_MESSAGES.overview],
            format_variables=self._overview_variables(settings, on=on, off=off, none=none),
        )

    def _overview_variables(
        self,
        settings: BotSettings,
        *,
        on: str,
        off: str,
        none: str,
    ) -> dict[str, str | int]:
        keywords = ", ".join(settings.keywords) if settings.keywords else none
        return {
            "scan_enabled": on if settings.scan_enabled else off,
            "poll_interval_minutes": settings.poll_interval_minutes,
            "work_start_hour": settings.work_start_hour,
            "work_end_hour": settings.work_end_hour,
            "max_bid_count": settings.max_bid_count,
            "is_remote_job": on if not settings.is_remote_job else off,
            "skip_premium": on if settings.skip_premium else off,
            "skip_personal": on if settings.skip_personal else off,
            "title_filter": on if USE_TITLE_FILTER else off,
            "keywords": ProjectFormatter.escape_markdown(keywords),
        }

    def toggle_auto_scan(self, message: Message) -> None:
        settings = self.settings_repo.toggle_scan_enabled()
        if settings.scan_enabled:
            self.scheduler.add_interval_job(
                self.scan_manager.run,
                job_id=BotScheduler.INTERVAL_SCAN_JOB_ID,
                minutes=settings.poll_interval_minutes,
            )
            message_key = SETTINGS_MESSAGES.auto_scan_enabled
        else:
            self.scheduler.remove_job(BotScheduler.INTERVAL_SCAN_JOB_ID)
            message_key = SETTINGS_MESSAGES.auto_scan_disabled
        self.reply_keyboard.show_settings_menu(
            message.chat.id,
            user_id=message.from_user.id,
            message_key=message_key,
        )

    def prompt_work_hours(self, message: Message) -> None:
        settings = self.settings_repo.get()
        self._enter(message.from_user.id, message.chat.id, SettingsStates.work_hours)
        self.bot._send_message(
            chat_id=message.chat.id,
            messages=self.messages[SETTINGS_MESSAGES.work_hours_prompt],
            format_variables={
                "work_start_hour": settings.work_start_hour,
                "work_end_hour": settings.work_end_hour,
            },
        )

    def prompt_poll_interval(self, message: Message) -> None:
        settings = self.settings_repo.get()
        self._enter(message.from_user.id, message.chat.id, SettingsStates.poll_interval)
        self.bot._send_message(
            chat_id=message.chat.id,
            messages=self.messages[SETTINGS_MESSAGES.poll_interval_prompt],
            format_variables={"poll_interval_minutes": settings.poll_interval_minutes},
        )

    def save_poll_interval(self, message: Message, state=None) -> None:
        minutes = self.validator.parse_poll_interval(message.text or "")
        if minutes is None:
            self._retry(message, SETTINGS_MESSAGES.invalid_interval)
            return

        settings = self.settings_repo.save_poll_interval(minutes)
        self._leave(message, state)
        self.scheduler.reschedule_interval_job(
            BotScheduler.INTERVAL_SCAN_JOB_ID,
            minutes=settings.poll_interval_minutes,
        )
        self._send_saved(message.chat.id, settings)

    def save_work_hours(self, message: Message, state=None) -> None:
        hours = self.validator.parse_work_hours(message.text or "")
        if hours is None:
            self._retry(message, SETTINGS_MESSAGES.invalid_work_hours)
            return

        start_hour, end_hour = hours
        settings = self.settings_repo.save_work_hours(start_hour, end_hour)
        self._leave(message, state)
        self._send_saved(message.chat.id, settings)

    def _send_saved(self, chat_id: int, settings) -> None:
        self.bot._send_message(
            chat_id=chat_id,
            messages=self.messages[SETTINGS_MESSAGES.saved],
            format_variables={
                "poll_interval_minutes": settings.poll_interval_minutes,
                "work_start_hour": settings.work_start_hour,
                "work_end_hour": settings.work_end_hour,
            },
        )
