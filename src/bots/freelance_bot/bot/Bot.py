from telebot.custom_filters import IsDigitFilter
from telebot.custom_filters import StateFilter
from telebot.custom_filters import TextMatchFilter
from telebot.states.sync.middleware import StateMiddleware

from bot_engine.bot.Bot import BaseBot
from bot_engine.bot.Filters import BaseAccessLevelFilter


class Bot(BaseBot):
    """Freelance bot."""

    def set_middleware(self) -> None:
        self._bot.add_custom_filter(StateFilter(self._bot))
        self._bot.add_custom_filter(IsDigitFilter())
        self._bot.add_custom_filter(TextMatchFilter())
        self._bot.add_custom_filter(BaseAccessLevelFilter(self._database, self.languages))

        self._bot.setup_middleware(StateMiddleware(self._bot))