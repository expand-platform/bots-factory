from bot_engine.data.Users import AccessLevel

from bots.school_bot.handlers.BotHandlers import BotHandlers


class GuestHandlers(BotHandlers):
    """Handlers for guests. Common guest UX can be added here later."""

    def set_handlers(self, access_level=[AccessLevel.GUEST]):
        pass
