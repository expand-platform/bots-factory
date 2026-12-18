from telebot.types import BotCommand

# ? bot engine
from bot_engine.languages.Locale import Locale
from bot_engine.data.Users import USER_ACTIONS
from bot_engine.data.Database import DB_DATA


# ? constats
from bots.referral_bot.config.BotCommands import BOT_COMMANDS
from bots.referral_bot.config.BotButtons import BOT_BUTTONS

from bots.referral_bot.data.links import NOTION_PAGE, TELEGRAM_LINKS, LANDING_URL


RU_LOCALE = Locale(
    language_name="ru",
    command_descriptions={
        BOT_COMMANDS.conditions: "Условия",
        BOT_COMMANDS.levels: "Твой заработок",
        BOT_COMMANDS.strategy: "Советы по рекламе",
        BOT_COMMANDS.facts: "О школе EXPAND",
    },
    button_texts={
        BOT_BUTTONS.languages: ["Русский", "Українська"],
    },
    messages={
        BOT_COMMANDS.start: [
            f"👋 Привет!\n\nЭто — реферальный бот онлайн-школы [«EXPAND»]({LANDING_URL}).\n\nМеня зовут Дамир, мой бот помогает мне находить новых студентов для EXPAND — платформы для изучения программирования и английского.",
            f"У нас есть [бот]({TELEGRAM_LINKS.platform_bot_external}), [сайт]({LANDING_URL}) и [платформа]({NOTION_PAGE.home}) с онлайн-материалами.",
            f"Ты *правда* можешь подзаработать с помощью этого бота, но для начала ознакомься с условиями в /{BOT_COMMANDS.conditions}",
        ],
        BOT_COMMANDS.conditions: [
            f"Я — учитель программирования и английского языка. Я ищу студентов, которые будут учиться у меня — и ты как раз можешь мне с этим помочь!\n\n🔗 *Что нужно сделать?*\n\n1. ✍ Для начала напиши своим друзьям и знакомым: спроси, не хотят ли они прийти на бесплатный урок к классному учителю\n\n2. 🤝 Если твои знакомые согласны, считай, половина работы уже сделана: я договорюсь с ними за оплату и вышлю тебе деньги на карту 💳\n\n💰 Процент и сумму твоего заработка смотри в /{BOT_COMMANDS.levels}"
        ],
        BOT_COMMANDS.levels: [
            f"На твой заработок влияют:\n\nа) Твой *уровень партнёра*\n\nб) И цена курса (сейчас это 2000 грн / месяц)\n\nДавай я покажу тебе уровни:",
            f"*🌱 Уровень 1:* 50% от суммы или *1000 грн* за первого студента",
            f"*🌿 Уровень 2:* 75% от суммы или *1500 грн* за второго студента",
            f"*🌵 Уровень 3:* 100% от суммы или *2000 грн* за третьего студента",
            f"За первый месяц ты можешь заработать от *1000 грн* до *4500 грн*, особо не напрягаясь.\n\nПросто советуй меня как классного учителя друзьям и знакомым. Кто-то откликнется, а если нет - я помогу с поиском",
            f"Что именно рассказывать и как рекламировать?\nЧитай в /{BOT_COMMANDS.facts} и /{BOT_COMMANDS.strategy}",
        ],
        BOT_COMMANDS.facts: [
            f"*9 фактов о Дамире и школе EXPAND*",
            f"🖖 1. Дамир работает учителем с 2020 года",
            f"🟢 2. Сначала он работал по найму, но затем открыл свою онлайн-школу [EXPAND]({LANDING_URL})",
            f"🐘 3. Дамир пишет код на 5 языках программирования: JavaScript, PHP, Python, C++ и C#",
            f"😀 4. Он также владеет английским на уровне B2",
            f"⭐ 5. Уроки в группе стоят 2000 грн в месяц, персональные - 3200 грн",
            f"⏳ 6. Урок идёт 90-120 минут",
            f"🔲 7. Занятия идут по выходным: в субботу и воскресенье",
            f"🔲 8. Все материалы EXPAND есть в открытом доступе: в [боте]({TELEGRAM_LINKS.platform_bot_external}) и на [платформе EXPAND]({NOTION_PAGE.home})",
            f"🔗 9. А вот и сам Дамир - в телеграме {TELEGRAM_LINKS.damir_teacher}",
            f"Ты можешь переслать эти смс друзьям и дать ссылки на [школу]({LANDING_URL}), [бот]({TELEGRAM_LINKS.platform_bot_external}) и [платформу]({NOTION_PAGE.home}) с бесплатными уроками",
            f"Не знаешь, с чего начать? Смотри советы по рекламе в /{BOT_COMMANDS.strategy}",
        ],
        BOT_COMMANDS.strategy: [
            f"Тебе ли не знать, что хорошего учителя очень трудно найти? Поверь: люди ещё скажут спасибо за хороший совет!",
            f"*Советы по рекламе*",
            f"🖖 1. Начни с простого. Напиши двум-трём друзьям и знакомым, которым интересен английский или программирование",
            f"🥨 2. Не сомневайся: теперь напиши тем, кому код и english могут и не быть интересными. Пройдись по контактам и напиши людям в инстаграме, телеграме, вайбере, фейсбуке",
            f"✅ 3. Хороший совет стоит денег: найди группу твоего города в телеграме, вайбере, фейсбуке и размести там короткий рекламный пост. Напиши, что недавно узнал о классном учителе и приглашаешь всех прийти на бесплатный урок!",
            f"💪 4. Прикрепи ссылки на [школу]({LANDING_URL}), [бот]({TELEGRAM_LINKS.platform_bot_external}) и [платформу]({NOTION_PAGE.home}) с бесплатными материалами",
            f"Все команды бота смотри в /{BOT_COMMANDS.info}",
        ],
        BOT_COMMANDS.info: [
            f"*Все команды бота*",
            f"🖖 Условия: /{BOT_COMMANDS.conditions}\n⭐ Уровни партнёра: /{BOT_COMMANDS.levels}\n📕 О школе EXPAND: /{BOT_COMMANDS.facts}\n🏆 Советы по рекламе: /{BOT_COMMANDS.strategy}",
            f"❓ Задать вопрос лично: {TELEGRAM_LINKS.damir_teacher}",
        ],
        BOT_COMMANDS.stats: [
            "*📊 Статистика*\n\n1. Всего пользователей: {users_count}\n\n*📈 7 дней*\n\n1. Новых регистраций: {new_users_last_week}\n2. Всего воспользовалось: {active_users_last_week}\n\n*📈 28 дней*\n\n1. Новых регистраций: {new_users_last_month}\n2. Всего воспользовалось: {active_users_last_month}",
        ],
    },
)
