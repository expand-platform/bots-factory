from bot_engine.data.Users import AccessLevel

from bots.school_bot.handlers.BotHandlers import BotHandlers


class UserHandlers(BotHandlers):
    """User-only handlers. Shared commands live in CommonHandlers."""

    def set_handlers(self, access_level=[AccessLevel.USER]):
        pass
