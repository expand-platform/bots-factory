from bot_engine.config.BotConfig import BaseBotConfig
from bot_engine.utils.Dotenv import Dotenv

dotenv = Dotenv()

class PlatformBotConfig(BaseBotConfig):
    pass
    

BOT_CONFIG = PlatformBotConfig(
    bot_token=dotenv.get("BOT_TOKEN") or "",
    environment=dotenv.get("ENVIRONMENT") or "DEVELOPMENT",
    port=dotenv.get_int("PORT") or 8000,
    default_language=dotenv.get("DEFAULT_LANGUAGE") or "ru",
    database_name=dotenv.get("DATABASE_NAME") or "",
    database_token=dotenv.get("DATABASE_TOKEN") or "",
    super_admin_id=dotenv.get_int("SUPER_ADMIN_ID"),
    admin_ids=dotenv.get_list_of_ints("ADMIN_IDS"),
)