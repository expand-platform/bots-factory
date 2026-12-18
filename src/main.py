#? bot engine
from bot_engine.capsules.Bots import Bots
#? config
from bot_engine.config.EngineConfig import EngineConfig
from bot_engine.utils.Dotenv import dotenv

ENGINE_CONFIG = EngineConfig(
    active_bot=dotenv.get("ACTIVE_BOT")
)

bots = Bots(active_bot=ENGINE_CONFIG.active_bot)
bots.select_bot()

