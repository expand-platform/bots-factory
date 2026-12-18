from dataclasses import dataclass, field
from datetime import datetime

from telebot.types import CallbackQuery, Message

from bot_engine.handlers.FeatureHandler import FeatureHandler
from bot_engine.handlers.ReplyKeyboard import ReplyKeyboardHandlers
from bot_engine.utils.DateTimeZones import DateTimeZones
from bots.freelance_bot.config.BotButtons import BOT_BUTTONS, JOB_ENABLE_CALLBACK
from bots.freelance_bot.config.BotCommands import ADMIN_COMMANDS
from bots.freelance_bot.config.BotMessages import SETTINGS_MESSAGES
from bots.freelance_bot.config.Settings import PROJECTS_CLEANUP_HOUR
from bots.freelance_bot.database.SettingsRepository import SettingsRepository
from bots.freelance_bot.handlers.keyboards.JobsInlineKeyboard import (
    JobRow,
    JobsInlineKeyboard,
)
from bots.freelance_bot.scheduler.BotScheduler import BotScheduler
from bots.freelance_bot.scanner.ScanManager import ScanManager


@dataclass
class JobsHandler(FeatureHandler):
    settings_repo: SettingsRepository
    scheduler: BotScheduler
    scan_manager: ScanManager
    inline_keyboard: JobsInlineKeyboard = field(init=False)

    def __post_init__(self) -> None:
        self.inline_keyboard = JobsInlineKeyboard(messages=self.messages)

    def set_handlers(
        self,
        *,
        reply: ReplyKeyboardHandlers,
        access_level: list,
    ) -> None:
        @self.telebot.message_handler(
            commands=[ADMIN_COMMANDS.scheduled],
            access_level=access_level,
        )
        def scheduled_command(message: Message) -> None:
            self.show_menu(message.chat.id, user_id=message.from_user.id)

        reply.on_reply_button(
            button_key=BOT_BUTTONS.jobs,
            handler=lambda message: self.show_menu(
                message.chat.id, user_id=message.from_user.id
            ),
            access_level=access_level,
            action_name=BOT_BUTTONS.jobs,
        )

        @self.telebot.callback_query_handler(
            func=lambda call: call.data == JOB_ENABLE_CALLBACK,
            access_level=access_level,
        )
        def enable_scan(call: CallbackQuery) -> None:
            self.enable_scan(call)

        @self.telebot.callback_query_handler(
            func=lambda call: self.inline_keyboard.parse_info_job_id(call.data)
            is not None,
            access_level=access_level,
        )
        def job_info(call: CallbackQuery) -> None:
            self.show_job_info(call)

        @self.telebot.callback_query_handler(
            func=lambda call: self.inline_keyboard.parse_cancel_job_id(call.data)
            is not None,
            access_level=access_level,
        )
        def cancel_job(call: CallbackQuery) -> None:
            self.cancel_job(call)

    def show_menu(self, chat_id: int, *, user_id: int | None = None) -> None:
        if user_id is not None:
            self.telebot.delete_state(user_id, chat_id)
        view = self.inline_keyboard.render(
            self._rows(),
            show_enable_scan=self._scan_missing(),
        )
        self.bot._send_message(
            chat_id=chat_id,
            messages=view.text,
            reply_markup=view.inline_keyboard,
            parse_mode=None,
        )

    def enable_scan(self, call: CallbackQuery) -> None:
        settings = self.settings_repo.save_scan_enabled(True)
        self.scheduler.add_interval_job(
            self.scan_manager.run,
            job_id=BotScheduler.INTERVAL_SCAN_JOB_ID,
            minutes=settings.poll_interval_minutes,
        )
        self.telebot.answer_callback_query(
            call.id,
            self.messages[SETTINGS_MESSAGES.jobs_enabled][0].format(
                poll_interval_minutes=settings.poll_interval_minutes
            ),
        )
        self._refresh(call)

    def show_job_info(self, call: CallbackQuery) -> None:
        job_id = self.inline_keyboard.parse_info_job_id(call.data)
        next_run = self._next_run_for(job_id)
        self.telebot.answer_callback_query(call.id, next_run)

    def cancel_job(self, call: CallbackQuery) -> None:
        job_id = self.inline_keyboard.parse_cancel_job_id(call.data)
        if job_id is None or job_id == BotScheduler.PROJECTS_CLEANUP_JOB_ID:
            self.telebot.answer_callback_query(call.id, "")
            return

        self.scheduler.remove_job(job_id)
        if job_id == BotScheduler.INTERVAL_SCAN_JOB_ID:
            self.settings_repo.save_scan_enabled(False)

        self.telebot.answer_callback_query(
            call.id,
            self.messages[SETTINGS_MESSAGES.jobs_cancelled][0].format(
                name=self._job_name(job_id)
            ),
        )
        self._refresh(call)

    def _refresh(self, call: CallbackQuery) -> None:
        view = self.inline_keyboard.render(
            self._rows(),
            show_enable_scan=self._scan_missing(),
        )
        try:
            self.telebot.edit_message_text(
                view.text,
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                reply_markup=view.inline_keyboard,
            )
        except Exception:
            self.show_menu(call.message.chat.id)

    def _rows(self) -> tuple[JobRow, ...]:
        settings = self.settings_repo.get()
        rows: list[JobRow] = []
        for job in self.scheduler.list_jobs():
            label = self._row_label(job.job_id, settings.poll_interval_minutes)
            rows.append(
                JobRow(
                    job_id=job.job_id,
                    text=label,
                    label=label,
                    cancellable=job.job_id != BotScheduler.PROJECTS_CLEANUP_JOB_ID,
                )
            )
        return tuple(rows)

    def _row_label(self, job_id: str, interval: int) -> str:
        if job_id == BotScheduler.INTERVAL_SCAN_JOB_ID:
            return self.messages[SETTINGS_MESSAGES.jobs_row_label][0].format(
                interval=interval
            )
        if job_id == BotScheduler.PROJECTS_CLEANUP_JOB_ID:
            return self.messages[SETTINGS_MESSAGES.jobs_cleanup_row][0].format(
                hour=PROJECTS_CLEANUP_HOUR
            )
        return job_id

    def _job_name(self, job_id: str) -> str:
        if job_id == BotScheduler.INTERVAL_SCAN_JOB_ID:
            return self.messages[SETTINGS_MESSAGES.jobs_poll_name][0]
        if job_id == BotScheduler.PROJECTS_CLEANUP_JOB_ID:
            return self.messages[SETTINGS_MESSAGES.jobs_cleanup_name][0]
        return job_id

    def _scan_missing(self) -> bool:
        return not any(
            job.job_id == BotScheduler.INTERVAL_SCAN_JOB_ID
            for job in self.scheduler.list_jobs()
        )

    def _next_run_for(self, job_id: str | None) -> str:
        if job_id is None:
            return ""
        for job in self.scheduler.list_jobs():
            if job.job_id == job_id:
                return self._format_next_run(job.next_run_time)
        return self.messages[SETTINGS_MESSAGES.jobs_no_next_run][0]

    def _format_next_run(self, when: datetime | None) -> str:
        if when is None:
            return self.messages[SETTINGS_MESSAGES.jobs_no_next_run][0]
        return DateTimeZones.to_local(when).strftime("%d.%m.%Y, %H:%M")
