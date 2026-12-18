from dataclasses import dataclass, field
from threading import Thread
from typing import Optional

from bot_engine.server.FastAPIServer import BaseFastAPIServer
from bot_engine.bot.Bot import BaseBot
from bot_engine.config.BotConfig import BaseBotConfig
from bot_engine.plugins.BaseScheduler import BaseScheduler


@dataclass
class FastAPIServer(BaseFastAPIServer):
    """Bot server built on top of FastAPIServer."""

    bot: BaseBot
    bot_config: BaseBotConfig
    scheduler: Optional[BaseScheduler] = None
    
    _bot_thread: Thread = field(init=False)

    def run_server_components(self) -> None:
        self._bot_thread = Thread(target=self.bot.start, name="BotThread", daemon=True)
        self._bot_thread.start()

    def stop_server_components(self) -> None:
        if self.scheduler:
            self.scheduler.stop()

        self.bot.disconnect()

        if self._bot_thread and self._bot_thread.is_alive():
            self._bot_thread.join()
