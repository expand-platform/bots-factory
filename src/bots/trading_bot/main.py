#? configs
from bot_engine.api.ApiClients import API_CLIENTS
from bots.trading_bot.config.langConfig import DEFAULT_LANGUAGE
from bots.trading_bot.bot.BotConfig import BOT_CONFIG
from bots.trading_bot.config.dbConfig import DATABASE_NAME
from bots.trading_bot.config.langConfig import DEFAULT_LANGUAGE

#? bot engine
from bot_engine.bot.Bot import BaseBot
from bot_engine.languages.Languages import Languages
from bot_engine.database.Database import BaseDatabase

#? engine customization
from bots.trading_bot.bot.BotPlugins import MyBotPlugins
from bots.trading_bot.server.Server import TradingBotServer

#? languages
from bots.trading_bot.locales.uk import UA_LOCALE
from bots.trading_bot.locales.ru import RU_LOCALE
  
#? dialogs
from bots.trading_bot.handlers.BotHandlers import BotHandlers
from bots.trading_bot.handlers.CommonHandlers import CommonHandlers
from bots.trading_bot.handlers.UserHandlers import UserHandlers
from bots.trading_bot.handlers.AdminHandlers import AdminHandlers

#? bot-specific settings (API etc)
from bot_engine.api.BinanceAPI import BinanceAPI

#? generic components
languages = Languages(active_lang=BOT_CONFIG.default_language)

#? core parts
db = BaseDatabase(
    BOT_CONFIG.database_token,
    BOT_CONFIG.database_name,
    BOT_CONFIG.super_admin_id,
    BOT_CONFIG.admin_ids,
    BOT_CONFIG=BOT_CONFIG
)
binance_api = BinanceAPI(token=BOT_CONFIG.binance_api_key, secret=BOT_CONFIG.binance_secret_key)
bot = BaseBot(db, languages, bot_config=BOT_CONFIG)

#? bot settings
bot_plugins = MyBotPlugins(languages=languages, db=db, bot=bot)

#? bot settings
bot_plugins.set_languages(locales=[UA_LOCALE, RU_LOCALE], bot_language=BOT_CONFIG.default_language)
bot_plugins.set_database()

#? Slash commands and user dialogs
bot_plugins.set_menu_commands()

#? bot handlers
bot_handlers = BotHandlers(db, languages, bot, bot_config=BOT_CONFIG)
# bot_handlers.add_api_client(client_name=API_CLIENTS.Binance, client_api=binance_api)

common_handlers = CommonHandlers(db, languages, bot, bot_config=BOT_CONFIG)
user_handlers = UserHandlers(db, languages, bot, bot_config=BOT_CONFIG)
admin_handlers = AdminHandlers(db, languages, bot, bot_config=BOT_CONFIG)

#? set handler 
bot_plugins.set_handlers(common_handlers)
bot_plugins.set_handlers(user_handlers)
bot_plugins.set_handlers(admin_handlers)

#? run server with bot
server = TradingBotServer(bot=bot, bot_config=BOT_CONFIG)
server.run()
