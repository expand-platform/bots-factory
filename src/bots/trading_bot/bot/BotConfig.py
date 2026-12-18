from bot_engine.config.BotConfig import BaseBotConfig
from bot_engine.utils.Dotenv import dotenv
from dataclasses import dataclass


@dataclass
class TradingBotConfig(BaseBotConfig):
    binance_testnet_api_key: str = ""
    binance_testnet_secret_key: str = ""
    binance_api_key: str = ""
    binance_secret_key: str = ""


BOT_CONFIG = TradingBotConfig(
    active_bot=dotenv.get("ACTIVE_BOT") or "",
    bot_token=dotenv.get("BOT_TOKEN") or "",
    environment=dotenv.get("ENVIRONMENT") or "DEVELOPMENT",
    port=dotenv.get_int("PORT") or 8000,
    default_language=dotenv.get("DEFAULT_LANGUAGE") or "ru",
    database_name=dotenv.get("DATABASE_NAME") or "",
    database_token=dotenv.get("DATABASE_TOKEN") or "",
    super_admin_id=dotenv.get_int("SUPER_ADMIN_ID"),
    admin_ids=dotenv.get_list_of_ints("ADMIN_IDS"),
    
    # binance_testnet_api_key = dotenv.get("BINANCE_TESTNET_API_KEY") or "",
    # binance_testnet_secret_key = dotenv.get("BINANCE_TESTNET_SECRET_KEY") or "",
    # binance_api_key = dotenv.get("BINANCE_API_KEY") or "",
    # binance_secret_key = dotenv.get("BINANCE_SECRET_KEY") or "",
)