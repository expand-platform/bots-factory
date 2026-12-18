# ? configs
from bots.school_bot.config.BotConfig import BOT_CONFIG

# ? bot engine
from bots.school_bot.bot.Bot import Bot
from bot_engine.languages.Languages import Languages
from bots.school_bot.database.Database import Database

# ? app
from bots.school_bot.app.App import App
from bots.school_bot.server.BotServer import FastAPIServer

# ? languages
from bots.school_bot.locales.ua import UA_LOCALE
from bots.school_bot.locales.ru import RU_LOCALE

# ? handlers
from bots.school_bot.handlers.CommonHandlers import CommonHandlers
from bots.school_bot.handlers.GuestHandlers import GuestHandlers
from bots.school_bot.handlers.UserHandlers import UserHandlers
from bots.school_bot.handlers.AdminHandlers import AdminHandlers


# ? core
languages = Languages(BOT_CONFIG.default_language)
db = Database(
    BOT_CONFIG.database_token,
    BOT_CONFIG.database_name,
    BOT_CONFIG.super_admin_id,
    BOT_CONFIG.admin_ids,
    BOT_CONFIG,
)
bot = Bot(db, languages, BOT_CONFIG)
server = FastAPIServer(bot=bot, bot_config=BOT_CONFIG)

# ? configuration
app = App(languages=languages, db=db, bot=bot, server=server)
app.set_languages(locales=[UA_LOCALE, RU_LOCALE], bot_language=BOT_CONFIG.default_language)
app.set_database()
app.set_menu_commands()

common_handlers = CommonHandlers(db, languages, bot, BOT_CONFIG)
guest_handlers = GuestHandlers(db, languages, bot, BOT_CONFIG)
user_handlers = UserHandlers(db, languages, bot, BOT_CONFIG)
admin_handlers = AdminHandlers(db, languages, bot, BOT_CONFIG)

app.set_handlers(common_handlers)
app.set_handlers(guest_handlers)
app.set_handlers(user_handlers)
app.set_handlers(admin_handlers)

app.run_server()
