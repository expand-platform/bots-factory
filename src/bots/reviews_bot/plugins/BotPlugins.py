from dataclasses import dataclass

#? bot-engine
from bot_engine.app.BaseApp import BaseApp
from bots.reviews_bot.handlers.BotHandlers import BotHandlers
# from bot_engine.config.BotConfig import BOT_CONFIG


@dataclass
class MyBotPlugins(BaseApp):
    def set_handlers(self, handlers: BotHandlers):
        handlers.set_handlers()
        print(f"🟢 Bot handlers set!")
        
        """ bulk updates - data tests """
        # self.db.bulk_update_time(collection="actions")
        
        # self.db.bulk_update(key="test", value=123)
        # self.db.bulk_delete_key(key="test")
        
        # admin_id = int(ADMIN_IDS[0])
        # self.db.bulk_delete(user_id=admin_id, collection="actions")
        




