#? bot engine
from bot_engine.languages.Locale import Locale

#? constats
from bots.referral_bot.config.BotCommands import BOT_COMMANDS
from bots.referral_bot.config.BotButtons import BOT_BUTTONS

from bots.referral_bot.data.links import NOTION_PAGE, TELEGRAM_LINKS, LANDING_URL, YOUTUBE_CHANNEL, INSTAGRAM_LINKS


UA_LOCALE = Locale(
    language_name="ua",
    
    command_descriptions = {
        BOT_COMMANDS.conditions: "Умови",
        BOT_COMMANDS.levels: "Скільки зароблю?",     
        BOT_COMMANDS.strategy: "Поради по рекламі",     
        BOT_COMMANDS.facts: "Про EXPAND",     
        BOT_COMMANDS.faq: "Часті питання",     
        BOT_COMMANDS.info: "Всі команди бота",     
    },

    button_texts = {
        BOT_BUTTONS.languages: ["Російська", "Українська"],
    },

    messages= { 
        BOT_COMMANDS.start: [
            f"👋 Привіт!\n\nЦе — бот онлайн-школи [«EXPAND»]({LANDING_URL}).\n\nМене звати Дамір, цей бот допомагає мені знаходити нових студентів для EXPAND — онлайн-школи програмування",
            f"В нас є:\n- [Instagram]({INSTAGRAM_LINKS.expand_code})\n- [бот]({TELEGRAM_LINKS.platform_bot_external}) для вивчення програмування\n- [сайт-візитка]({LANDING_URL})\n- [Платформа]({NOTION_PAGE.home}) з безкоштовними матеріалами\n- [Ютуб]({YOUTUBE_CHANNEL}) з відео та курсами",
            f"Ти *справді* можеш заробити з цим ботом, але спершу ознайомся з умовами /{BOT_COMMANDS.conditions} та частими питаннями {TELEGRAM_LINKS.faq}",
        ], 

        BOT_COMMANDS.conditions: [
            f"Я — вчитель програмування. Я шукаю студентів, які будуть навчатись у мене — і ти можеш мені з цим допомогти!\n\n🔗 *Що треба робити?*\n\n1. ✍ Спочатку напиши своїм друзям і знайомим: запитай, чи не хочуть вони прийти на безкоштовний урок\n\n2. 🤝 Якщо знайомі погодяться, вважай, половина справи готова: я домовлюся з ними про оплату і надішлю тобі гроші на карту 💳\n\n💰 Суму твого заробітку дивись у /{BOT_COMMANDS.levels}"
        ],

        BOT_COMMANDS.levels: [
            f"На твій заробіток впливають:\n\nа) *Рівень партнера*\n\nб) І ціна курсу: зараз це 3200 грн/місяць\n\nДавай я покажу тобі рівні:",
            f"*🌱 Рівень 1:* *2000 грн* за першого студента",
            f"*🌿 Рівень 2:* *2 400 грн* за другого студента",
            f"*🌵 Рівень 3:* *3 200 грн* за третього студента",
            f"За місяць можна заробити від *2000 грн* до *4 000 грн*, не напрягаючись.\n\nПросто порадь мене як гарного викладача усім друзям і знайомим. Хтось - та й обов'язково відгукнеться, а якщо ні — я з радістю допоможу з пошуком",
            f"Що саме писати друзям і що про мене казати?\nЧитай у /{BOT_COMMANDS.facts} та /{BOT_COMMANDS.strategy}"
        ],

        BOT_COMMANDS.facts: [
            f"*10 фактів про Даміра та школу EXPAND*",
            f"🖖 1. Дамір працює викладачем з 2020 року",
            f"🟢 2. Спочатку Дамір працював по найму, але потім запустив свою онлайн-школу [EXPAND]({LANDING_URL})",
            f"🐘 3. Дамір програмує на 5 мовах: JavaScript, PHP, Python, C++ та C#",
            f"😀 4. Він також володіє англійською на рівні B1, тому може допомогти трішки підтягнути й англійську",
            f"⭐ 5. Навчання коштує 3200 грн на місяць",
            f"⏳ 6. Урок триває 90-120 хвилин",
            f"🥨 7. У групі 2-3 студенти (в нас немає великих груп)",
            f"🔲 8. Заняття проходять по вихідним, в суботу та неділю",
            f"🔲 9. Всі навчальні матеріали є у відкритому доступі: у [боті]({TELEGRAM_LINKS.platform_bot_external}) та на [платформі EXPAND]({NOTION_PAGE.home})",
            f"🔗 10. А ось і сам Дамір — у телеграмі {TELEGRAM_LINKS.damir_teacher}",
            f"Ти можеш переслати ці смс друзям і дати посилання на [школу]({LANDING_URL}), [бот]({TELEGRAM_LINKS.platform_bot_external}), [платформу]({NOTION_PAGE.home}) з безкоштовними уроками, [інстаграм]({INSTAGRAM_LINKS.expand_code}) або [Ютуб]({YOUTUBE_CHANNEL}).",
            f"Не знаєш, з чого почати? Дивись поради по рекламі у /{BOT_COMMANDS.strategy}",
        ],

        BOT_COMMANDS.strategy: [
            f"Я вневнений, ти знаєш: хорошого вчителя знайти *дуже важко*. Повір: люди ще скажуть тобі спасибі за гарну пораду!",
            f"*Поради по рекламі*",
            f"🖖 1. Почни з простого. Напиши двом-трьом друзям і знайомим, яким цікаве програмування",
            f"🥨 2. Не хвилюйся і тепер спокійно напиши тим, кому програмування може і не бути цікавими. Пройдися по контактам і напиши людям в інстаграмі, телеграмі, вайбері, фейсбуці",
            f"✅ 3. Хороша порада коштує грошей: знайди групу твого міста в телеграмі, вайбері, фейсбуці, тікток і розмісти там короткий рекламний пост. Напиши, що дізнався про класного вчителя і запрошуєш всіх прийти на безкоштовний урок!",
            f"💪 4. Додай посилання на [школу]({LANDING_URL}), [бот]({TELEGRAM_LINKS.platform_bot_external}), [платформу]({NOTION_PAGE.home}) з матеріалами, [інстаграм]({INSTAGRAM_LINKS.expand_code}) та [Ютуб]({YOUTUBE_CHANNEL}): це допоможе рекламі",
            f"От і все! Пробуй шукати і обов'язкого когось знайдеш!",
            f"Залишились питання? Дивись /{BOT_COMMANDS.faq}",
        ],

        BOT_COMMANDS.faq: [
            f"❓*Часті питання*",
            f"1. А це схема якась у вас, виходить?\n\n2. А куди відправляти контакти знайомих?\n\n3. А я вам пришлю контакти, а як потім ви зі мною розрахуєтесь?\n\nЯ зібрав усі питання в одном місці і прошу тебе ознайомитись тут {TELEGRAM_LINKS.faq}",           
        ],
        
        BOT_COMMANDS.info: [
            f"*Всі команди бота*",
            f"🖖 Умови: /{BOT_COMMANDS.conditions}\n⭐ Скільки можна заробити: /{BOT_COMMANDS.levels}\n📕 Про EXPAND: /{BOT_COMMANDS.facts}\n🏆 Поради щодо реклами: /{BOT_COMMANDS.strategy}",            
            f"*Корисні посилання*\n- [Лендінг]({LANDING_URL}) школи\n- [Бот]({TELEGRAM_LINKS.platform_bot_external}) з матеріалами\n- [Платформа]({NOTION_PAGE.home}) з безкоштовними курсами\n- [Ютуб]({YOUTUBE_CHANNEL})\n- [Інстаграм]({INSTAGRAM_LINKS.expand_code})",            
            f"❓ Задати питання особисто: {TELEGRAM_LINKS.damir_teacher}"
        ],
        
        #? Admin
        BOT_COMMANDS.stats: [
            "*📊 Статистика*\n\n1. Всього користувачiв: {users_count}\n\n*📈 7 днiв*\n\n2. Нових реєстрацій: {new_users_last_week}\n2. Заходило у бот: {active_users_last_week}\n\n*📈 28 днiв*\n\n1. Нових реєстрацій: {new_users_last_month}\n2. Заходило у бот: {active_users_last_month}\n\n*📈 90 днiв*\n\n1. Нових реєстрацій: {new_users_last_quarter}\n2. Заходило у бот: {active_users_last_quarter}\n\nБот створений: {first_user_joined_date}",
        ],
    }
)
