# ? bot engine
from bot_engine.languages.Locale import Locale, MessagePrefix

#? constats
from bots.trading_bot.config.commands import USER_COMMANDS
from bots.trading_bot.config.buttons import BOT_BUTTONS


UA_LOCALE = Locale(
    language_name="ua",

    command_descriptions = {
        USER_COMMANDS.start: "Почати роботу",
        USER_COMMANDS.info: "Справка",     
    },

    button_texts = {
        BOT_BUTTONS.languages: ["Русский", "Українська"], 
    },

    messages= { 
        USER_COMMANDS.start: [
            "Привiт! Я - бот-помочник для трейдинга.\nЯ могу:\n- рассказать последние новости\n- узнать цену актива\n- сделать прогноз по активу\n- выставить ордер на покупку/продажу\n- или начать торговать вместо тебя.\nС чего начнём?",
        ], 
        USER_COMMANDS.info: [
            "🍂 Cправка по боту: ",
        ], 
    }
)
