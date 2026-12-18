import asyncio
from os import getenv
from threading import Thread
from dataclasses import dataclass, field

import uvicorn
from fastapi import FastAPI
from contextlib import asynccontextmanager

#? bot engine
from bot_engine.config.BotConfig import BaseBotConfig, Environment


@dataclass
class BaseFastAPIServer:
    """Base FastAPI server class"""
    bot_config: BaseBotConfig
    
    _app: FastAPI = field(init=False)
    _hotkey_listener_thread: Thread | None = field(default=None, init=False)
    _uvicorn_server: uvicorn.Server = field(init=False)

    _is_shutting_down: bool = field(default=False, init=False)
    


    def __post_init__(self):
        self._app = FastAPI(lifespan=self._lifespan)
        self._app.add_api_route("/health", self._health, methods=["GET"])

    @staticmethod
    async def _health() -> dict[str, str]:
        return {"status": "ok"}


    #? server run logic
    @asynccontextmanager
    async def _lifespan(self, app: FastAPI):
        print("⚡ FastAPI server started.")
        self.start_threads()
        try:
            yield
        finally:
            self.shutdown()


    def start_threads(self):
        if self.bot_config.environment.lower() in {"development", "testing"}:
            print("⚠️ Running in development/testing environment. Ctrl+C will stop the server immediately without graceful shutdown.")
            self._start_ctrl_c_listener()
        self.run_server_components()


    #? custom plug-ins
    def run_server_components(self):
        """ 
            Define your custom logic here.

            For example, you can start a bot thread here:
            
            self.bot_thread = Thread(target=self.Bot.start, name="BotThread", daemon=True)
            self.bot_thread.start()
        """
        pass


    def stop_server_components(self):
        """ 
            Define your custom components stop logic here.

            For example, you can disconnect your bot:

            self.bot.disconnect()
            
            if self._bot_thread and self._bot_thread.is_alive():
                self._bot_thread.join()
        """
        pass


    
    #? ctrl-c handling
    def _start_ctrl_c_listener(self):
        try:
            from keyboard import add_hotkey
        except Exception:
            print("⚠️ keyboard hotkey unavailable; use SIGINT to stop.")
            return

        self._hotkey_listener_thread = Thread(
            target=lambda: add_hotkey("ctrl+c", self.shutdown),
            name="HotkeyListener",
        )
        self._hotkey_listener_thread.start()


    #? run and stop server
    def run(self, host: str | None = None, port: int | None = None) -> None:
        is_production = (
            self.bot_config.environment.lower() == Environment.production
            or bool(getenv("RAILWAY_ENVIRONMENT"))
        )
        bind_host = host or ("0.0.0.0" if is_production else "127.0.0.1")
        bind_port = self.bot_config.port if port is None else port
        config = uvicorn.Config(self._app, host=bind_host, port=bind_port)
        self._uvicorn_server = uvicorn.Server(config)
        try:
            asyncio.run(self._uvicorn_server.serve())
        except KeyboardInterrupt:
            print("👋 Shutdown complete (graceful KeyboardInterrupt).")


    def shutdown(self):
        if self._is_shutting_down:
            return
        self._is_shutting_down = True

        print("🛑 Shutting down...")
        self.stop_server_components()

        if hasattr(self, "_uvicorn_server"):
            self._uvicorn_server.should_exit = True

        if self.bot_config.environment.lower() in {"development", "testing"}:
            if self._hotkey_listener_thread and self._hotkey_listener_thread.is_alive():
                self._hotkey_listener_thread.join()

        print("❌ FastAPI server stopped.")
