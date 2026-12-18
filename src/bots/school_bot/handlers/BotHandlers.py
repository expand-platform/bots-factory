from dataclasses import dataclass

from bot_engine.handlers.Handlers import Handlers


@dataclass
class BotHandlers(Handlers):
    """Base class for school_bot handler groups."""
