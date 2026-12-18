#
#? core
from bot_engine.config.BotConfig import BOT_CONFIG
from bot_engine.languages.Languages import Languages
from bot_engine.database.Database import BaseDatabase
from bot_engine.bot.Bot import BaseBot

#? engine customization
from bots.referral_bot.plugins.BotPlugins import MyBotPlugins
from bots.referral_bot.server.BotServer import BotServer

#? languages
from bots.referral_bot.locales.ua import UA_LOCALE
from bots.referral_bot.locales.ru import RU_LOCALE 

#? plugins
from bots.referral_bot.handlers.BotHandlers import BotHandlers
from bots.referral_bot.handlers.UserHandlers import UserHandlers
from bots.referral_bot.handlers.AdminHandlers import AdminHandlers
from bots.referral_bot.handlers.CommonHandlers import CommonHandlers


#? Core 
languages = Languages(active_lang=BOT_CONFIG.default_language)
db = BaseDatabase(BOT_CONFIG.database_token, BOT_CONFIG.database_name, BOT_CONFIG.super_admin_id, BOT_CONFIG.admin_ids)
bot = BaseBot(db, languages)

#? Plugins aka bot settings: db, slash commands, user dialogs
bot_plugins = MyBotPlugins(languages=languages, db=db, bot=bot)
bot_plugins.set_languages(locales=[UA_LOCALE, RU_LOCALE], bot_language=BOT_CONFIG.default_language)
bot_plugins.set_database()
bot_plugins.set_menu_commands()

#? handlers
bot_handlers = BotHandlers(db, languages, bot)
common_handlers = CommonHandlers(db, languages, bot)
user_handlers = UserHandlers(db, languages, bot)
admin_handlers = AdminHandlers(db, languages, bot)

bot_plugins.set_handlers(common_handlers)
bot_plugins.set_handlers(user_handlers)
bot_plugins.set_handlers(admin_handlers)

#? server
server = BotServer(bot=bot)
server.run()
