# ? bot engine
from bot_engine.languages.Locale import Locale, MessagePrefix

#? constats
from bots.trading_bot.config.commands import USER_COMMANDS
from bots.trading_bot.config.buttons import BOT_BUTTONS

from bot_engine.data.Links import TELEGRAM_LINKS, YOUTUBE_LINKS, WEBSITE_DOMAIN


RU_LOCALE = Locale(
    language_name="ru",

    command_descriptions = {
        USER_COMMANDS.start: "Старт",
        USER_COMMANDS.info: "Справка",     
    },

    button_texts = {
        BOT_BUTTONS.languages: ["Русский", "Українська"], 
    },

    messages= { 
        USER_COMMANDS.start: [
            "Привет! Я - бот-помочник для трейдинга.\nЯ могу:\n\n1. Рассказать последние новости\n2. Узнать цену актива\n3. Сделать прогноз по активу\n4. Выставить ордер на покупку/продажу\n4. Или поторговать вместо тебя.\n\nС чего желаешь начать?",
        ], 
        USER_COMMANDS.info: [
            "🍂 Cправка о боте: ",
        ], 
    }
)
