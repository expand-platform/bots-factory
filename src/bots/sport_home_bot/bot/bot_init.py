from dotenv import load_dotenv

# ? constants
from bot_engine.config.BotConfig import Environment
from bots.sport_home_bot.parser.CSVParser import CSVParser
from data.constants import ENVIRONMENT

# ? components
from apscheduler.schedulers.background import BackgroundScheduler
from bots.sport_home_bot.parser.zelart_parser import PrestaShopParser

# ? data
from bots.sport_home_bot.data.BotConfig import BOT_CONFIG
from bots.sport_home_bot.parser.CSVParser import CSV_URL_PRODUCTION, CSV_URL_TEST

# ? bot engine
from bots.sport_home_bot.database.mongodb import Database
from bots.sport_home_bot.bot.Bot import Bot
from bots.sport_home_bot.bot.Handlers import Handlers
from bots.sport_home_bot.bot.helpers import HandlerHelpers


def start_bot():
    """initializes core modules"""
    print(f"✅ Bot launched!")
    load_dotenv()

    db = Database(bot_config=BOT_CONFIG)
    bot = Bot(database=db, bot_config=BOT_CONFIG)

    # ? scheduler
    scheduler = BackgroundScheduler()
    hour, minute = db.get_parse_time()
    scheduler.start()

    # ? Parsers

    csv_url = CSV_URL_PRODUCTION
    if BOT_CONFIG.environment == Environment.development:
        csv_url = CSV_URL_TEST

    csv_parser = CSVParser(database=db, url=csv_url)
    zelart_parser = PrestaShopParser(bot=bot, database=db)

    # ? helpers
    helpers = HandlerHelpers(
        bot=bot._bot,
        database=db,
        bot_config=BOT_CONFIG,
        scheduler=scheduler,
        parser=zelart_parser,
        csv_parser=csv_parser,
    )
    helpers.schedule_parse_time(hour=hour, minute=minute)

    # ? handlers
    handlers = Handlers(
        bot=bot._bot,
        database=db,
        bot_config=BOT_CONFIG,
        helpers=helpers,
        scheduler=scheduler,
        parser=zelart_parser,
        csv_parser=csv_parser,
    )
    handlers.setup_command_handlers()

    # ? start bot
    if BOT_CONFIG.environment == ENVIRONMENT.development:
        print("⚙️  Bot is running in development mode")
        bot._bot.infinity_polling()

    elif BOT_CONFIG.environment == ENVIRONMENT.production:
        print("🌐  Bot is running in production mode")
        bot._bot.infinity_polling()

    else:
        raise Exception("❌ Set ENVIRONMENT in .env file!")
