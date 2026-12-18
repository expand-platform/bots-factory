from dataclasses import dataclass

from bot_engine.app.BaseApp import BaseApp
from bot_engine.handlers.Handlers import Handlers


@dataclass
class App(BaseApp):
    def set_database(self) -> None:
        self.db.cache_users()

    def set_handlers(self, handlers: Handlers) -> None:
        handlers.set_handlers()
        print("🟢 Bot handlers set!")

    def run_server(self) -> None:
        self.server.run()
