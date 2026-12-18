from dataclasses import dataclass

from bot_engine.handlers.Handlers import Handlers


@dataclass
class BotHandlers(Handlers):
    """Base class for freelance_bot handler groups."""
