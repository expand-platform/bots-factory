from dataclasses import dataclass

from bot_engine.config.BotConfig import BaseBotConfig, Environment
from bot_engine.utils.Dotenv import Dotenv

dotenv = Dotenv()


@dataclass
class BotConfig(BaseBotConfig):
    fh_api_token: str = ""
    fh_login: str = ""
    fh_password: str = ""


BOT_CONFIG = BotConfig(
    active_bot=dotenv.get("ACTIVE_BOT") or "",
    bot_token=dotenv.get("BOT_TOKEN") or "",
    environment=dotenv.get("ENVIRONMENT") or Environment.development,
    port=dotenv.get_int("PORT") or 8000,
    default_language=dotenv.get("DEFAULT_LANGUAGE") or "ru",
    database_name=dotenv.get("DATABASE_NAME") or "",
    database_token=dotenv.get("DATABASE_TOKEN") or "",
    super_admin_id=dotenv.get_int("SUPER_ADMIN_ID"),
    admin_ids=dotenv.get_list_of_ints("ADMIN_IDS"),
    fh_api_token=dotenv.get("FH_API_TOKEN") or "",
    fh_login=dotenv.get("FH_LOGIN") or "",
    fh_password=dotenv.get("FH_PASSWORD") or "",
)
