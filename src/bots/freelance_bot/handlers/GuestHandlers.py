"""Reserved for multi-user. Пока все handlers в AdminHandlers (super_admin only)."""

from bot_engine.data.Users import AccessLevel

from bots.freelance_bot.handlers.BotHandlers import BotHandlers


class GuestHandlers(BotHandlers):
    def set_handlers(self, access_level=[AccessLevel.GUEST]):
        pass
