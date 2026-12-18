from dataclasses import dataclass, field

#? bot-engine
from bot_engine.app.BaseApp import BaseApp
from bots.platform_bot.handlers.BotHandlers import BotHandlers


@dataclass
class MyBotPlugins(BaseApp):
    def set_handlers(self, handlers: BotHandlers):
        handlers.set_handlers()
        print(f"🟢 Bot handlers set!")
        




