from bot_engine.languages.Locale import Locale

from bots.freelance_bot.config.BotButtons import BOT_BUTTONS
from bots.freelance_bot.config.BotCommands import ADMIN_COMMANDS, USER_COMMANDS
from bots.freelance_bot.config.BotMessages import SETTINGS_MESSAGES, TODAY_MESSAGES


UA_LOCALE = Locale(
    language_name="ua",
    command_descriptions={
        USER_COMMANDS.start: "Запуск бота",
        ADMIN_COMMANDS.parse: "Перевірити проєкти зараз",
        ADMIN_COMMANDS.today: "Звіт за сьогодні",
        ADMIN_COMMANDS.settings: "Поточні налаштування",
        ADMIN_COMMANDS.clean: "Очистити надіслані проєкти",
        ADMIN_COMMANDS.categories: "Категорії та навички",
        ADMIN_COMMANDS.scheduled: "Заплановані задачі",
    },
    button_texts={
        BOT_BUTTONS.main_menu: ["🏠 Головне меню"],
        BOT_BUTTONS.settings: ["⚙️ Налаштування"],
        BOT_BUTTONS.work_hours: ["🕐 Робочі години"],
        BOT_BUTTONS.auto_scan: ["Авто сканування ✅", "Авто сканування ❌"],
        BOT_BUTTONS.poll_interval: ["⏱ Інтервал парсингу"],
        BOT_BUTTONS.keywords: ["🔑 Ключові слова заголовків"],
        BOT_BUTTONS.categories: ["📂 Категорії"],
        BOT_BUTTONS.project_filters: ["🔍 Фільтри проєктів"],
        BOT_BUTTONS.jobs: ["📅 Задачі"],
        BOT_BUTTONS.back: ["◀️ Назад"],
    },
    messages={
        ADMIN_COMMANDS.clean: ["Колекцію проєктів очищено. Видалено: {count}"],
        SETTINGS_MESSAGES.overview: [
            "Опитування: *{scan_enabled}*\n"
            "Інтервал: *кожні {poll_interval_minutes} хв*\n"
            "Робочі години: *{work_start_hour}:00 – {work_end_hour}:00 (Пн–Пт)*\n"
            "\n"
            "Відгуків менше: *{max_bid_count}*\n"
            "Лише проєкти: *{is_remote_job}*\n"
            "\n"
            "Без преміум: *{skip_premium}*\n"
            "Без персональних: *{skip_personal}*\n"
            "Фільтр заголовка: *{title_filter}*\n"
            "\n"
            "Ключові слова: *{keywords}*"
        ],
        SETTINGS_MESSAGES.overview_none: ["немає"],
        TODAY_MESSAGES.summary: [
            "Нових проєктів сьогодні:\nЗа твоїм профілем: {count}"
        ],
        TODAY_MESSAGES.low_bids: ["Менше {max_bids} відгуків:\n\n{items}"],
        TODAY_MESSAGES.low_bids_empty: ["Проєктів з малою кількістю відгуків немає"],
        TODAY_MESSAGES.high_budget: [
            "Найдорожчі проєкти:\n(> {min_budget} грн)\n\n{items}"
        ],
        TODAY_MESSAGES.high_budget_empty: ["Проєктів з великим гонораром немає"],
        TODAY_MESSAGES.item: [
            "*{title}*\n{bids}\n\n🔗[Посилання]({url})"
        ],
        TODAY_MESSAGES.item_with_budget: [
            "*{title}*\n{budget}\n{bids}\n\n🔗[Посилання]({url})"
        ],
        TODAY_MESSAGES.profile: ["Проєкти за сьогодні\n\n{items}"],
        TODAY_MESSAGES.profile_more: ["{items}"],
        TODAY_MESSAGES.profile_empty: ["Проєктів за профілем немає"],
        TODAY_MESSAGES.profile_item: [
            "{index}. *{title}*\n{bids}\n{budget}\n🔗[Посилання]({url})"
        ],
        SETTINGS_MESSAGES.filters_title: ["Фільтри проєктів"],
        SETTINGS_MESSAGES.filters_body: [
            "Відгуків менше: {max_bid_count}\n"
            "Лише проєкти: {is_remote_job}\n"
            "Без преміум: {skip_premium}\n"
            "Без персональних: {skip_personal}"
        ],
        SETTINGS_MESSAGES.filter_on: ["увімк"],
        SETTINGS_MESSAGES.filter_off: ["вимк"],
        SETTINGS_MESSAGES.filter_bids_button: ["Відгуки: <{max_bid_count}"],
        SETTINGS_MESSAGES.filter_remote_button: ["Лише проєкти: {state}"],
        SETTINGS_MESSAGES.filter_premium_button: ["Без преміум: {state}"],
        SETTINGS_MESSAGES.filter_personal_button: ["Без персональних: {state}"],
        SETTINGS_MESSAGES.max_bid_prompt: [
            "Введіть максимальну кількість відгуків (ціле, наприклад 35).",
            "Проєкти з такою ж або більшою кількістю відгуків пропускаємо.",
            "Зараз: менше {max_bid_count}.",
        ],
        SETTINGS_MESSAGES.invalid_max_bid: [
            "Невірне число. Введіть ціле від 1 до 500."
        ],
        SETTINGS_MESSAGES.jobs_title: ["Заплановані задачі"],
        SETTINGS_MESSAGES.jobs_empty: [
            "Немає запланованих задач. Опитування вимкнено."
        ],
        SETTINGS_MESSAGES.jobs_item: [
            "{index}. {name}\nкожні {interval} хв\nнаступний запуск: {next_run}"
        ],
        SETTINGS_MESSAGES.jobs_row_label: ["Interval parsing {interval}m"],
        SETTINGS_MESSAGES.jobs_no_next_run: ["немає наступного запуску"],
        SETTINGS_MESSAGES.jobs_cancel_button: ["Зупинити ❌"],
        SETTINGS_MESSAGES.jobs_enable_button: ["Увімкнути опитування"],
        SETTINGS_MESSAGES.jobs_cancelled: ["Задачу скасовано: {name}"],
        SETTINGS_MESSAGES.jobs_enabled: [
            "Опитування увімкнено. Інтервал: кожні {poll_interval_minutes} хв."
        ],
        SETTINGS_MESSAGES.jobs_poll_name: ["Опитування FreelanceHunt"],
        SETTINGS_MESSAGES.jobs_cleanup_row: ["Очищення проєктів {hour}:00"],
        SETTINGS_MESSAGES.jobs_cleanup_name: ["Очищення проєктів"],
        SETTINGS_MESSAGES.auto_scan_enabled: ["Авто сканування увімкнено."],
        SETTINGS_MESSAGES.auto_scan_disabled: ["Авто сканування вимкнено."],
    },
)
