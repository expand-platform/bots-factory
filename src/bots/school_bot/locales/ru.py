# ? bot engine
from bot_engine.languages.Locale import Locale, MessagePrefix

# ? constats
from bots.school_bot.config.BotCommands import (
    ADMIN_COMMANDS,
    GUEST_COMMANDS,
    USER_COMMANDS,
)
from bots.school_bot.config.BotButtons import BOT_BUTTONS

from bot_engine.data.Links import (
    TELEGRAM_LINKS,
    YOUTUBE_LINKS,
    WEBSITE_DOMAIN,
)


RU_LOCALE = Locale(
    language_name="ru",
    command_descriptions={
        USER_COMMANDS.schedule: "Расписание",
        USER_COMMANDS.plan: "План",
        USER_COMMANDS.payment: "Оплата",
        USER_COMMANDS.version: "Что нового в боте?",
    },
    button_texts={
        BOT_BUTTONS.languages: ["Русский", "Українська"],
        BOT_BUTTONS.days_of_the_week: [
            "Понедельник",
            "Вторник",
            "Среда",
            "Четверг",
            "Пятница",
            "Суббота",
            "Воскресенье",
        ],
        BOT_BUTTONS.confirm: ["Да ✅", "Нет ❌"],
        BOT_BUTTONS.plan_actions: ["Очистить 🗑️", "Изменить ✍️"],
    },
    messages={
        GUEST_COMMANDS.start: [
            "Привет, {}!",
            f"Этот бот - приватный. Он доступен только студентам платформы EXPAND."
            f"Ты можешь посмотреть мой [ютуб]({YOUTUBE_LINKS.channel}), [сайт]({WEBSITE_DOMAIN}) или написать мне [лично]({TELEGRAM_LINKS.best_prepod}), чтобы записаться к нам на обучение",
        ],
        
        USER_COMMANDS.start: [
            "Привет, {}! \n\nЧудный день, не так ли?",
            f"/{USER_COMMANDS.schedule} Когда мой урок?\n/{USER_COMMANDS.plan} План\n/{USER_COMMANDS.payment} Оплата\n/{USER_COMMANDS.version} Что нового в боте?",
        ],
        USER_COMMANDS.plan + MessagePrefix.sequence_start: ["▶ Твой план"],
        USER_COMMANDS.schedule: [
            "Ссылка на Zoom:\nhttps://us04web.zoom.us/j/5302871397?pwd=b1hVdmRKWXpvc3Vkblo5WkxmamVCdz09",
        ],
        USER_COMMANDS.schedule + "_link": [
            "Ссылка на Zoom:\nhttps://us04web.zoom.us/j/5302871397?pwd=b1hVdmRKWXpvc3Vkblo5WkxmamVCdz09"
        ],
        USER_COMMANDS.payment: [
            "Цена в этом месяце: _{} грн_",
            "*{}* уроки в этом месяце",
            "Показать реквизиты: /card",
        ],

        USER_COMMANDS.card: [
            "Приватбанк, Лукьяненко Д.",
            "`5457 0825 1987 4544`",
            "Монобанк, Лукьяненко О.",
            "`4441 1110 0790 1022`",
        ],
        
        USER_COMMANDS.version: ["Что нового в боте 👓"],

        
        #? /ps
        ADMIN_COMMANDS.ps: ["Получил денежек: *{} грн*", "В пути: *{} грн*"],

        #? /nv
        ADMIN_COMMANDS.nv: ["{}, какой номер новой версии❓"],
        ADMIN_COMMANDS.nv + "_latest": ["Последняя версия: {}"],
        ADMIN_COMMANDS.nv + "_prompt_changelog": [
            "Теперь кратко опиши изменения в новой версии (их увидят твои студенты)"
        ],
        ADMIN_COMMANDS.nv + "_invalid_number": [
            "Введи правильный номер версии, например 2.12 или 3.0"
        ],
        ADMIN_COMMANDS.nv + MessagePrefix.success: [
            "Новая версия бота опубликована в /version 😎"
        ],
        ADMIN_COMMANDS.nv + MessagePrefix.failed: ["❌ Не удалось опубликовать версию"],
        
        #? /us
        ADMIN_COMMANDS.us: ["▶ Какой день меняем?"],
        ADMIN_COMMANDS.us + "_new_schedule": ["✍ Впиши новое расписание"],
        ADMIN_COMMANDS.us + MessagePrefix.failed: ["❌ Не удалось обновить расписание"],
        ADMIN_COMMANDS.us + MessagePrefix.success: ["⏰ Новое расписание прибыло! Смотри /schedule"],
        
        #? /cs
        ADMIN_COMMANDS.cs: ["▶ Какой день хочешь очистить?"],
        ADMIN_COMMANDS.cs + MessagePrefix.failed: ["⚠ Расписание и так пустое или случилась ошибка /schedule"],
        ADMIN_COMMANDS.cs + MessagePrefix.success: ["🧹 Расписание на выбранный день очищено! Смотри /schedule"],
        
        #? /uu
        ADMIN_COMMANDS.uu + MessagePrefix.sequence_start: ["▶ Выбери пользователя"],
        ADMIN_COMMANDS.uu + "_select_key": ["🦆 Что меняем?"],
        ADMIN_COMMANDS.uu + MessagePrefix.type_new_value: ["✍ Новое значение"],
        ADMIN_COMMANDS.uu + MessagePrefix.failed: ["❌ Не удалось обновить пользователя"],
        ADMIN_COMMANDS.uu + MessagePrefix.success: ["✅ Пользователь обновлён! Смотри /payment"],
        
        #? payment
        ADMIN_COMMANDS.payment + MessagePrefix.sequence_start: ["Статус оплаты"],
        ADMIN_COMMANDS.payment + MessagePrefix.failed: ["❌ Не удалось обновить оплату"],
        ADMIN_COMMANDS.payment + MessagePrefix.success: ["✅ Оплата изменилась! Смотри /payment"],

        #? /ru
        ADMIN_COMMANDS.ru + MessagePrefix.sequence_start: ["▶ Кого удаляем?"],
        ADMIN_COMMANDS.ru + "_confirm": ["Ты уверен?"],
        ADMIN_COMMANDS.ru + MessagePrefix.failed: ["❌ Не удалось удалить студента"],
        ADMIN_COMMANDS.ru + MessagePrefix.success: ["Студент удалён"],

        #? /plan
        ADMIN_COMMANDS.plan + MessagePrefix.sequence_start: ["▶ План занятий"],
        ADMIN_COMMANDS.plan + "_empty": ["—"],
        ADMIN_COMMANDS.plan + "_new": ["Впиши новый план по студенту"],
        ADMIN_COMMANDS.plan + "_edit": ["✍ Впиши обновлённый план"],
        ADMIN_COMMANDS.plan + "_cleared": ["🧹 План очищен"],
        ADMIN_COMMANDS.plan + MessagePrefix.failed: ["❌ Не удалось сохранить план"],
        ADMIN_COMMANDS.plan + MessagePrefix.success: ["✅ План сохранён"],
    },
)






