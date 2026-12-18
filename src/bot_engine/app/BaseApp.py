from dataclasses import dataclass, field
from abc import abstractmethod
from typing import Any, Optional

from bot_engine.languages.Locale import Locale
from bot_engine.languages.Languages import Languages
from bot_engine.bot.Bot import BaseBot
from bot_engine.database.Database import BaseDatabase
from bot_engine.plugins.BaseScheduler import BaseScheduler
from bot_engine.server.FastAPIServer import BaseFastAPIServer


@dataclass
class BaseApp:
    """
    App dependencies manager (template method).

    Typical order in main.py:
        app.set_languages → set_database → set_menu_commands → set_repositories → set_api → set_extra_settings → set_handlers* → set_scheduler

    Scheduler wiring (either approach):
        app.set_scheduler(app.configure_scheduler())
        # or in main: scheduler.add_interval_job(worker.run, ...) then set_scheduler(scheduler)
    """

    languages: Languages
    db: BaseDatabase
    bot: BaseBot

    server: BaseFastAPIServer

    handlers: Any = field(init=False)
    scheduler: Optional[BaseScheduler] = field(default=None, init=False)
    api: Any = field(default=None, init=False)

    @abstractmethod
    def get_database(self) -> None:
        """ Setup database and it's repositories """
        pass

    #! backward compatibility
    # def set_database(self) -> None:
    #     """Connects MongoDB, prepares cache for users."""
        # self.db.cache_users()

    def set_languages(self, locales: list[Locale], bot_language: str) -> None:
        """Sets locales and active language."""
        for locale in locales:
            self.languages.add_locale(locale)

        self.languages.set_active_language(bot_language)
        print(f"🌐 {bot_language} language set!")

    def set_menu_commands(self) -> None:
        """Sets bot menu commands."""
        menu_commands = self.languages.get_menu_commands()

        self.bot._bot.set_my_commands([])
        self.bot._bot.set_my_commands(commands=menu_commands)
        print("🔉 Slash commands set!")

    def set_handlers(self, handlers: Any) -> None:
        """
        Register handler groups. Override in bot-specific App:

            def set_handlers(self, handlers: Handlers) -> None:
                handlers.set_handlers()
        """
        pass

    def set_scheduler(self, scheduler: BaseScheduler) -> None:
        """
        Build scheduler and queue jobs before start().
        """
        pass

    #! Backward compatibility
    # def set_scheduler(self, scheduler: BaseScheduler) -> None:
    #     """Start scheduler instance created in configure_scheduler() or main.py."""
    #     scheduler.start()
    #     self.scheduler = scheduler
    #     print(f"🗓 Scheduler connected: {scheduler.__class__.__name__}")

    def set_api(self, api: Any) -> None:
        """Attach JSON/SDK API client created in main.py."""
        self.api = api
        print(f"🔌 API connected: {api.__class__.__name__}")

    def set_extra_settings(self) -> None:
        """
        Optional hook after handlers / before scheduler. Examples:
        """
        pass

    @abstractmethod
    def run_server(self) -> None:
        """Run server."""
        pass