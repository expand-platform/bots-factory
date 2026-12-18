# ? configs
from bots.freelance_bot.config.BotConfig import BOT_CONFIG

# ? bot engine
from bots.freelance_bot.bot.Bot import Bot
from bot_engine.languages.Languages import Languages
from bots.freelance_bot.database.Database import Database

# ? app
from bots.freelance_bot.scheduler.BotScheduler import BotScheduler
from bots.freelance_bot.api.FreelanceHuntApi import FreelanceHuntApi
from bots.freelance_bot.app.App import App
from bots.freelance_bot.server.BotServer import FastAPIServer

# ? languages
from bots.freelance_bot.locales.ua import UA_LOCALE
from bots.freelance_bot.locales.ru import RU_LOCALE

# ? handlers (пока только super_admin)
from bots.freelance_bot.handlers.AdminHandlers import AdminHandlers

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
api = FreelanceHuntApi(token=BOT_CONFIG.fh_api_token)
scheduler = BotScheduler(bot=bot, config=BOT_CONFIG, database=db)
server = FastAPIServer(bot=bot, bot_config=BOT_CONFIG, scheduler=scheduler)

# ? configuration
app = App(languages=languages, db=db, bot=bot, server=server)
app.set_languages(locales=[UA_LOCALE, RU_LOCALE], bot_language=BOT_CONFIG.default_language)
app.set_database()
app.set_menu_commands()
app.set_repositories()
app.set_api(api)
app.set_extra_settings()

admin_handlers = AdminHandlers(
    db,
    languages,
    bot,
    BOT_CONFIG,
    scan_manager=app.scan_manager,
    settings_repo=app.settings_repo,
    skills_repo=app.skills_repo,
    projects_repo=app.projects_repo,
    scheduler=scheduler,
    today_report_builder=app.today_report_builder,
    notifier=app.notifier,
)
app.set_handlers(admin_handlers)
app.set_scheduler(scheduler)

app.run_server()
