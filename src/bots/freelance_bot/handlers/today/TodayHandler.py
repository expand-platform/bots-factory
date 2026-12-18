from dataclasses import dataclass

from telebot.types import Message

from bot_engine.api.ApiClients import ApiError
from bot_engine.handlers.FeatureHandler import FeatureHandler
from bots.freelance_bot.config.BotCommands import ADMIN_COMMANDS
from bots.freelance_bot.projects.TelegramNotifier import TelegramNotifier
from bots.freelance_bot.projects.TodayReport import TodayReportBuilder


@dataclass
class TodayHandler(FeatureHandler):
    builder: TodayReportBuilder
    notifier: TelegramNotifier

    def set_handlers(self, *, access_level: list) -> None:
        @self.telebot.message_handler(
            commands=[ADMIN_COMMANDS.today],
            access_level=access_level,
        )
        def today_command(message: Message) -> None:
            self.send_report(message)

    def send_report(self, message: Message) -> None:
        self.telebot.delete_state(message.from_user.id, message.chat.id)
        try:
            report = self.builder.build()
        except ApiError as error:
            self.notifier.notify_api_error(message.chat.id, error)
            return
        self.notifier.notify_today_report(message.chat.id, report)
        print(
            f"📋 Today report: profile={report.profile_count}, "
            f"listed={len(report.profile)}, low_bid={len(report.low_bid)}, "
            f"high_budget={len(report.high_budget)}"
        )
