from telebot.types import BotCommand
#? bot engine
from bot_engine.languages.Locale import Locale
from bot_engine.data.Users import USER_ACTIONS

#? constats
from bots.reviews_bot.config.BotCommands import BOT_COMMANDS
from bots.reviews_bot.config.BotButtons import BOT_BUTTONS

from bots.reviews_bot.data.links import NOTION_PAGE, TELEGRAM_LINKS, LANDING_URL, YOUTUBE_CHANNEL


UA_LOCALE = Locale(
    language_name="ua",
    
    command_descriptions = {
        # BOT_COMMANDS.conditions: "Умови",
        # BOT_COMMANDS.levels: "Твій заробіток",     
        # BOT_COMMANDS.strategy: "Поради для реклами",     
        # BOT_COMMANDS.facts: "Про школу EXPAND",     
        # BOT_COMMANDS.faq: "Часті питання",     
        # BOT_COMMANDS.info: "Всі команди бота",     
    },

    button_texts = {
        BOT_BUTTONS.languages: ["Російська", "Українська"],
    },

    messages= { 
        # BOT_COMMANDS.start: [
        #     f"👋 Привіт!\n\nЦе — реферальний бот онлайн-школи [«EXPAND»]({LANDING_URL}).\n\nМене звати Дамір, цей бот допомагає мені знаходити нових студентів для EXPAND — платформи вивчення програмування та англійської.",
        #     f"В нас є [бот]({TELEGRAM_LINKS.platform_bot_external}), [сайт]({LANDING_URL}), [платформа]({NOTION_PAGE.home}) з матеріалами та [Ютуб]({YOUTUBE_CHANNEL}).",
        #     f"Ти *справді* можеш заробити з цим ботом: ознайомся з умовами /{BOT_COMMANDS.conditions} та частими питаннями в {TELEGRAM_LINKS.faq_direct}",
        # ], 

        # BOT_COMMANDS.conditions: [
        #     f"Я — вчитель програмування та англійської. Я шукаю студентів, які будуть навчатись у мене — і ти можеш мені з цим допомогти!\n\n🔗 *Що треба робити?*\n\n1. ✍ Спочатку напиши своїм друзям і знайомим: запитай, чи не хочуть вони прийти на безкоштовний урок до класного вчителя\n\n2. 🤝 Якщо знайомі погодяться, вважай, половина діла зроблена: я домовлюся з ними про оплату і надішлю тобі гроші на карту 💳\n\n💰 Відсоток і суму твого заробітку дивись у /{BOT_COMMANDS.levels}"
        # ],

        # BOT_COMMANDS.levels: [
        #     f"На твій заробіток впливають:\n\nа) *Рівень партнера*\n\nб) І ціна курсу: зараз це 2000 грн/місяць\n\nДавай я покажу тобі рівні:",
        #     f"*🌱 Рівень 1:* 50% від суми або *1000 грн* за першого студента",
        #     f"*🌿 Рівень 2:* 75% від суми або *1500 грн* за другого студента",
        #     f"*🌵 Рівень 3:* 100% від суми або *2000 грн* за третього студента",
        #     f"За перший місяць ти можеш заробити від *1000 грн* до *4500 грн*, не напрягаючись.\n\nПросто порадь мене як класного вчителя друзям і знайомим. Хтось обов'язково відгукнеться, а якщо ні — я допоможу з пошуком",
        #     f"Що саме писати друзям і як мене рекламувати?\nЧитай у /{BOT_COMMANDS.facts} та /{BOT_COMMANDS.strategy}"
        # ],

        # BOT_COMMANDS.facts: [
        #     f"*9 фактів про Даміра та школу EXPAND*",
        #     f"🖖 1. Дамір працює вчителем з 2020 року",
        #     f"🟢 2. Спочатку він працював по найму, але потім відкрив свою онлайн-школу [EXPAND]({LANDING_URL})",
        #     f"🐘 3. Дамір програмує на 5 мовах: JavaScript, PHP, Python, C++ та C#",
        #     f"😀 4. Він також володіє англійською на рівні B2",
        #     f"⭐ 5. Заняття в групі коштують 2000 грн на місяць, персональні — 3200 грн",
        #     f"⏳ 6. Урок триває 90-120 хвилин",
        #     f"🔲 7. Заняття проходять у вихідні: в суботу та неділю",
        #     f"🔲 8. Всі матеріали EXPAND є у відкритому доступі: у [боті]({TELEGRAM_LINKS.platform_bot_external}) та на [платформі EXPAND]({NOTION_PAGE.home})",
        #     f"🔗 9. А ось і сам Дамір — у телеграмі {TELEGRAM_LINKS.damir_teacher_direct}",
        #     f"Ти можеш переслати ці смс друзям і дати посилання на [школу]({LANDING_URL}), [бот]({TELEGRAM_LINKS.platform_bot_external}), [платформу]({NOTION_PAGE.home}) з безкоштовними уроками та [Ютуб]({YOUTUBE_CHANNEL}).",
        #     f"Не знаєш, з чого почати? Дивись поради по рекламі у /{BOT_COMMANDS.strategy}",
        # ],

        # BOT_COMMANDS.strategy: [
        #     f"Ти точно знаєш, що хорошого вчителя важко знайти. Повір: люди ще скажуть тобі дякую за гарну пораду!",
        #     f"*Поради по рекламі*",
        #     f"🖖 1. Почни з простого. Напиши двом-трьом друзям і знайомим, яким цікава англійська або програмування",
        #     f"🥨 2. Не хвилюйся і тепер спокійно напиши тим, кому код і english можуть і не бути цікавими. Пройдися по контактам і напиши людям в інстаграмі, телеграмі, вайбері, фейсбуці",
        #     f"✅ 3. Хороша порада коштує грошей: знайди групу твого міста в телеграмі, вайбері, фейсбуці і розмісти там короткий рекламний пост. Напиши, що недавно дізнався про класного вчителя і запрошуєш всіх прийти на безкоштовний урок!",
        #     f"💪 4. Додай посилання на [школу]({LANDING_URL}), [бот]({TELEGRAM_LINKS.platform_bot_external}), [платформу]({NOTION_PAGE.home}) з матеріалами та [Ютуб]({YOUTUBE_CHANNEL}). Це правда корисно і допоможе рекламі!",
        #     f"От і все! Пробуй і обов'язкого все вийде!",
        #     f"Залишились питання? Дивись /{BOT_COMMANDS.faq}",
        # ],

        # BOT_COMMANDS.faq: [
        #     f"*Відповіді на часті питання*",
        #     f"❓ Часто в мене запитують\n\n1. А це схема якась, виходить?\n\n2. А куди відправляти контакти знайомих?\n\n3. А я вам пришлю контакти, а як потім ви зі мною розрахуєтесь?\n\nЯ зібрав усі питання в одном місці і прошу тебе ознайомитись {TELEGRAM_LINKS.faq_direct}",           
        # ],
        
        # BOT_COMMANDS.info: [
        #     f"*Всі команди бота*",
        #     f"🖖 Умови: /{BOT_COMMANDS.conditions}\n⭐ Рівні партнера: /{BOT_COMMANDS.levels}\n📕 Про школу EXPAND: /{BOT_COMMANDS.facts}\n🏆 Поради щодо реклами: /{BOT_COMMANDS.strategy}",            
        #     f"*Корисні посилання*\n- [Лендінг]({LANDING_URL}) школи\n- [Бот]({TELEGRAM_LINKS.platform_bot_external}) з матеріалами\n- [Платформа]({NOTION_PAGE.home}) з безкоштовними курсами\n- [Ютуб]({YOUTUBE_CHANNEL})",            
        #     f"❓ Задати питання особисто: {TELEGRAM_LINKS.damir_teacher_direct}"
        # ],
        
        # #? Admin
        # BOT_COMMANDS.stats: [
        #     "*📊 Статистика*\n\n1. Всього користувачiв: {users_count}\n\n*📈 7 днiв*\n\n2. Нових реєстрацій: {new_users_last_week}\n2. Заходило у бот: {active_users_last_week}\n\n*📈 28 днiв*\n\n1. Нових реєстрацій: {new_users_last_month}\n2. Заходило у бот: {active_users_last_month}\n\n*📈 90 днiв*\n\n1. Нових реєстрацій: {new_users_last_quarter}\n2. Заходило у бот: {active_users_last_quarter}",
        # ],
    }
)
