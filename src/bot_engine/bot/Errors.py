from dataclasses import dataclass
from re import sub, escape

from telebot import ExceptionHandler


class BotErrorHanlder(ExceptionHandler):
    def handle(self, exception):
        print("Exception occured: ", exception)


@dataclass
class Markdown:
    @staticmethod
    def escape_markdown(text: str) -> str:
        """Escapes Telegram Markdown special characters."""
        escape_chars = r'_*[]()~`>#+-=|{}.!'
        return sub(f'([{escape(escape_chars)}])', r'\\\1', text)