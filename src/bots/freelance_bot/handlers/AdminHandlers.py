from dataclasses import dataclass

from telebot.types import Message

from bot_engine.data.Database import DB_DATA
from bot_engine.data.Users import AccessLevel

from bots.freelance_bot.config.BotButtons import BOT_BUTTONS, collect_menu_button_labels
from bots.freelance_bot.config.BotCommands import ADMIN_COMMANDS
from bots.freelance_bot.database.ProjectsRepository import ProjectsRepository
from bots.freelance_bot.database.SettingsRepository import SettingsRepository
from bots.freelance_bot.database.SkillsRepository import SkillsRepository
from bots.freelance_bot.handlers.BotHandlers import BotHandlers
from bots.freelance_bot.handlers.categories.CategoriesHandler import CategoriesHandler
from bots.freelance_bot.handlers.filters.ProjectFiltersHandler import (
    ProjectFiltersHandler,
)
from bots.freelance_bot.handlers.jobs.JobsHandler import JobsHandler
from bots.freelance_bot.handlers.keyboards.SettingsReplyKeyboard import (
    SettingsReplyKeyboard,
)
from bots.freelance_bot.handlers.settings.SettingsHandler import SettingsHandler
from bots.freelance_bot.handlers.title_filter.TitleFilterHandler import (
    TitleFilterHandler,
)
from bots.freelance_bot.handlers.today.TodayHandler import TodayHandler
from bots.freelance_bot.projects.TelegramNotifier import TelegramNotifier
from bots.freelance_bot.projects.TodayReport import TodayReportBuilder
from bots.freelance_bot.scheduler.BotScheduler import BotScheduler
from bots.freelance_bot.scanner.ScanManager import ScanManager

SUPER_ADMIN_ONLY = [AccessLevel.SUPER_ADMIN]


@dataclass
class AdminHandlers(BotHandlers):
    """Все команды и reply-кнопки — только super_admin."""

    scan_manager: ScanManager
    settings_repo: SettingsRepository
    skills_repo: SkillsRepository
    projects_repo: ProjectsRepository
    scheduler: BotScheduler
    today_report_builder: TodayReportBuilder
    notifier: TelegramNotifier

    def set_handlers(self, access_level=SUPER_ADMIN_ONLY) -> None:
        reply_keyboard = SettingsReplyKeyboard(
            reply=self._ReplyKeyboard,
            messages=self._messages,
            telebot=self._bot,
            settings_repo=self.settings_repo,
        )
        is_free_text = (
            lambda message: message.text not in collect_menu_button_labels(self.languages)
        )

        self.set_command_handlers(access_level, reply_keyboard)
        self.set_navigation_handlers(access_level, reply_keyboard)
        self.set_settings_handlers(access_level, is_free_text, reply_keyboard)
        self.set_title_filter_handlers(access_level, is_free_text)
        self.set_project_filters_handlers(access_level, is_free_text)
        self.set_jobs_handlers(access_level)
        self.set_today_handlers(access_level)
        self.set_categories_handlers(access_level, is_free_text)

    def set_command_handlers(
        self,
        access_level: list,
        reply_keyboard: SettingsReplyKeyboard,
    ) -> None:
        @self._bot.message_handler(commands=[ADMIN_COMMANDS.start], access_level=access_level)
        def admin_start(message: Message) -> None:
            print("🟢 admin /start")

            db_response = self._Helpers.get_data_from_db(
                requested_data=DB_DATA.first_name,
                message=message,
            )
            start_messages = self._messages[ADMIN_COMMANDS.start]
            if len(start_messages) > 1:
                self.bot._send_message(
                    chat_id=message.chat.id,
                    messages=start_messages[:-1],
                    format_variables=db_response.data,
                )
            reply_keyboard.show_main_menu(
                message.chat.id,
                user_id=message.from_user.id,
                format_variables=db_response.data,
            )
            self._Helpers.record_action(message, ADMIN_COMMANDS.start)

        @self._bot.message_handler(commands=[ADMIN_COMMANDS.parse], access_level=access_level)
        def parse_now(message: Message) -> None:
            self.scan_manager.run(manual=True, chat_id=message.chat.id)
            self._Helpers.record_action(message, ADMIN_COMMANDS.parse)

        @self._bot.message_handler(commands=[ADMIN_COMMANDS.clean], access_level=access_level)
        def clean_projects(message: Message) -> None:
            deleted = self.projects_repo.clear()
            self.bot._send_message(
                chat_id=message.chat.id,
                messages=self._messages[ADMIN_COMMANDS.clean],
                format_variables={"count": deleted},
            )
            self._Helpers.record_action(message, ADMIN_COMMANDS.clean)

    def set_navigation_handlers(
        self,
        access_level: list,
        reply_keyboard: SettingsReplyKeyboard,
    ) -> None:
        self._ReplyKeyboard.on_reply_button(
            button_key=BOT_BUTTONS.main_menu,
            handler=lambda message: reply_keyboard.show_main_menu(
                message.chat.id, user_id=message.from_user.id
            ),
            access_level=access_level,
            action_name=BOT_BUTTONS.main_menu,
        )
        self._ReplyKeyboard.on_reply_button(
            button_key=BOT_BUTTONS.settings,
            handler=lambda message: reply_keyboard.show_settings_menu(
                message.chat.id, user_id=message.from_user.id
            ),
            access_level=access_level,
            action_name=BOT_BUTTONS.settings,
        )
        self._ReplyKeyboard.on_reply_button(
            button_key=BOT_BUTTONS.back,
            handler=reply_keyboard.go_back,
            access_level=access_level,
            action_name=BOT_BUTTONS.back,
        )

    def set_settings_handlers(
        self,
        access_level: list,
        is_free_text,
        reply_keyboard: SettingsReplyKeyboard,
    ) -> None:
        SettingsHandler(
            bot=self.bot,
            messages=self._messages,
            settings_repo=self.settings_repo,
            scheduler=self.scheduler,
            scan_manager=self.scan_manager,
            reply_keyboard=reply_keyboard,
        ).set_handlers(
            reply=self._ReplyKeyboard,
            access_level=access_level,
            is_free_text=is_free_text,
        )

    def set_title_filter_handlers(
        self,
        access_level: list,
        is_free_text,
    ) -> None:
        TitleFilterHandler(
            bot=self.bot,
            messages=self._messages,
            settings_repo=self.settings_repo,
        ).set_handlers(
            reply=self._ReplyKeyboard,
            access_level=access_level,
            is_free_text=is_free_text,
        )

    def set_project_filters_handlers(
        self,
        access_level: list,
        is_free_text,
    ) -> None:
        ProjectFiltersHandler(
            bot=self.bot,
            messages=self._messages,
            settings_repo=self.settings_repo,
        ).set_handlers(
            reply=self._ReplyKeyboard,
            access_level=access_level,
            is_free_text=is_free_text,
        )

    def set_jobs_handlers(
        self,
        access_level: list,
    ) -> None:
        JobsHandler(
            bot=self.bot,
            messages=self._messages,
            settings_repo=self.settings_repo,
            scheduler=self.scheduler,
            scan_manager=self.scan_manager,
        ).set_handlers(
            reply=self._ReplyKeyboard,
            access_level=access_level,
        )

    def set_today_handlers(self, access_level: list) -> None:
        TodayHandler(
            bot=self.bot,
            messages=self._messages,
            builder=self.today_report_builder,
            notifier=self.notifier,
        ).set_handlers(access_level=access_level)

    def set_categories_handlers(
        self,
        access_level: list,
        is_free_text,
    ) -> None:
        CategoriesHandler(
            bot=self.bot,
            messages=self._messages,
            skills_repo=self.skills_repo,
        ).set_handlers(
            reply=self._ReplyKeyboard,
            access_level=access_level,
            is_free_text=is_free_text,
        )
