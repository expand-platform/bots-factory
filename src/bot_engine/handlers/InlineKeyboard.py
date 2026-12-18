from dataclasses import dataclass, field
from typing import List

# ? telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ? data and configs
from bot_engine.data.Database import DB_DATA
from bot_engine.data.Users import USER_ACTIONS, ACCESS_LEVEL

# ? engine
from bot_engine.bot.Bot import BaseBot
from bot_engine.database.Database import BaseDatabase
from bot_engine.languages.Languages import Languages
from bot_engine.handlers.HandlerHelpers import HandlerHelpers


@dataclass
class InlineKeyboardHandlers:
    database: BaseDatabase
    languages: Languages
    bot: BaseBot
    helpers: HandlerHelpers

    def create_keyboard(
        self,
        button_texts: str | list[str],
        callback_prefix: str,
        buttons_in_row: int = 2,
    ) -> InlineKeyboardMarkup:
        """creates inline buttons from given text or data from db"""

        if isinstance(button_texts, str):
            return self.create_keyboard_from_db_data(
                button_texts, buttons_in_row, callback_prefix
            )
        return self.create_keyboard_from_text(
            button_texts, buttons_in_row, callback_prefix
        )


    def create_keyboard_from_text(self, button_texts: list[str], buttons_in_row: int, callback_prefix: str):
        """ creates a keyboard from a list of strings """
        keyboard = InlineKeyboardMarkup(keyboard=[], row_width=buttons_in_row)
        # print("🐍 create_keyboard_from_text ~ callback_prefix",callback_prefix)
        
        for id, button_text in enumerate(button_texts):
            button = InlineKeyboardButton(
                text=button_text, callback_data=f"{callback_prefix}-{button_text}-{id}" 
            )
            keyboard.add(button)
        return keyboard
    

    def create_keyboard_from_db_data(self, button_texts: str, buttons_in_row: int, callback_prefix: str):
        """creates keyboard from database data """
        keyboard = InlineKeyboardMarkup(keyboard=[], row_width=buttons_in_row)
        
        data_from_db = self.helpers.get_data_from_db(requested_data=button_texts)
        print("🐍 data_from_db",data_from_db)
        # print("🐍 data_from_db data",data_from_db.data)
        
        if not isinstance(data_from_db.data[0], List):
            print("Creating keyboard with raw indexes..")
            for id, button_value in enumerate(data_from_db.data):
                button = InlineKeyboardButton(
                    text=button_value, callback_data=f"{callback_prefix}-{button_value}-{id}" 
                )
                keyboard.add(button)
        
        if isinstance(data_from_db.data[0], List) and isinstance(data_from_db.data[1], List):
            print("Creating keyboard with given indexes..")
            print(data_from_db.data[0], data_from_db.data[1])
            for object_id, button_value in zip(data_from_db.data[0], data_from_db.data[1]):
                button = InlineKeyboardButton(
                    text=button_value, callback_data=f"{callback_prefix}-{button_value}-{object_id}" 
                )
                keyboard.add(button)
        
        return keyboard

  