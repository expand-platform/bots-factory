from bot_engine.languages.Locale import Locale

from bots.freelance_bot.config.BotButtons import BOT_BUTTONS
from bots.freelance_bot.config.BotCommands import (
    ADMIN_COMMANDS,
    GUEST_COMMANDS,
    USER_COMMANDS,
)
from bots.freelance_bot.config.BotMessages import POLL_MESSAGES, SETTINGS_MESSAGES, TODAY_MESSAGES


RU_LOCALE = Locale(
    language_name="ru",
    command_descriptions={
        USER_COMMANDS.start: "Запуск бота",
        ADMIN_COMMANDS.parse: "Проверить проекты сейчас",
        ADMIN_COMMANDS.today: "Отчёт за сегодня",
        ADMIN_COMMANDS.settings: "Текущие настройки",
        ADMIN_COMMANDS.clean: "Очистить отправленные проекты",
        ADMIN_COMMANDS.categories: "Категории и навыки",
        ADMIN_COMMANDS.scheduled: "Запланированные задачи",
    },
    button_texts={
        BOT_BUTTONS.main_menu: ["🏠 Главное меню"],
        BOT_BUTTONS.settings: ["⚙️ Настройки"],
        BOT_BUTTONS.work_hours: ["🕐 Рабочие часы"],
        BOT_BUTTONS.auto_scan: ["Авто сканирование ✅", "Авто сканирование ❌"],
        BOT_BUTTONS.poll_interval: ["⏱ Интервал парсинга"],
        BOT_BUTTONS.keywords: ["🔑 Ключевые слова заголовков"],
        BOT_BUTTONS.categories: ["📂 Категории проектов"],
        BOT_BUTTONS.project_filters: ["🔍 Фильтры проектов"],
        BOT_BUTTONS.jobs: ["📅 Задачи"],
        BOT_BUTTONS.back: ["◀️ Назад"],
    },
    messages={
        GUEST_COMMANDS.start: [
            "Привет, {}!",
            "Это FreelanceHunt bot — мониторинг новых проектов с freelancehunt.com.",
            "Бот приватный. Если нужен доступ — напиши администратору.",
        ],
        USER_COMMANDS.start: [
            "Привет, {}!",
            "FreelanceHunt bot запущен.",
            "Новые проекты с freelancehunt.com будут приходить сюда в рабочие часы.",
        ],
        ADMIN_COMMANDS.start: [
            "Привет, {}!",
            "Используй /parse для ручной проверки, /today для отчёта за сегодня, /settings чтобы посмотреть настройки, /categories для категорий, /clean чтобы сбросить список отправленных, или кнопку «Настройки».",
        ],
        POLL_MESSAGES.main_menu: [
            "Главное меню:\n/parse — начать поиск\n/today — отчёт за сегодня\n/settings — текущие настройки\n/categories — категории и навыки\n/scheduled — запланированные задачи\n/clean — очистить отправленные проекты",
        ],
        POLL_MESSAGES.no_new_projects: ["Пока новых проектов нет"],
        ADMIN_COMMANDS.clean: ["Коллекция проектов очищена. Удалено: {count}"],
        POLL_MESSAGES.project: [
            "*{title}*\n\n{category}\n\n{budget}\n{bids}\n\n{excerpt}\n\n🔗[Ссылка]({url})\n\n{published_at}",
        ],
        POLL_MESSAGES.budget_missing: ["бюджет не указан"],
        POLL_MESSAGES.published_today: ["Сегодня, {time}"],
        POLL_MESSAGES.published_yesterday: ["Вчера, {time}"],
        POLL_MESSAGES.published_older: ["{date}, {time}"],
        POLL_MESSAGES.bids: ["Откликнулось: *{count}*"],
        POLL_MESSAGES.error: ["Ошибка парсинга:\n{error}"],
        POLL_MESSAGES.blocked: [
            "FreelanceHunt: запрос заблокирован.\n{error}\nЦикл пропущен."
        ],
        TODAY_MESSAGES.summary: [
            "Новых проектов сегодня:\nПо твоему профилю: {count}"
        ],
        TODAY_MESSAGES.low_bids: ["Меньше {max_bids} откликов:\n\n{items}"],
        TODAY_MESSAGES.low_bids_empty: ["Проектов с малым числом откликов нет"],
        TODAY_MESSAGES.high_budget: [
            "Самые дорогие проекты:\n(> {min_budget} грн)\n\n{items}"
        ],
        TODAY_MESSAGES.high_budget_empty: ["Проектов с большим гонораром нет"],
        TODAY_MESSAGES.item: [
            "*{title}*\n{bids}\n\n🔗[Ссылка]({url})"
        ],
        TODAY_MESSAGES.item_with_budget: [
            "*{title}*\n{budget}\n{bids}\n\n🔗[Ссылка]({url})"
        ],
        TODAY_MESSAGES.profile: ["Проекты за сегодня\n\n{items}"],
        TODAY_MESSAGES.profile_more: ["{items}"],
        TODAY_MESSAGES.profile_empty: ["Проектов по профилю нет"],
        TODAY_MESSAGES.profile_item: [
            "{index}. *{title}*\n{bids}\n{budget}\n🔗[Ссылка]({url})"
        ],
        POLL_MESSAGES.settings_menu: ["Выбери настройку:"],
        SETTINGS_MESSAGES.work_hours_prompt: [
            "Введите рабочие часы в формате *7-19* (начало и конец, Пн–Пт).",
            "Сейчас: {work_start_hour}:00 – {work_end_hour}:00",
        ],
        SETTINGS_MESSAGES.poll_interval_prompt: [
            "Введите интервал парсинга в минутах (целое число, например 60).",
            "Сейчас: каждые {poll_interval_minutes} мин.",
        ],
        SETTINGS_MESSAGES.overview: [
            "Опрос: *{scan_enabled}*\n"
            "Интервал: *каждые {poll_interval_minutes} мин*\n"
            "Рабочие часы: *{work_start_hour}:00 – {work_end_hour}:00 (Пн–Пт)*\n"
            "\n"
            "Откликов меньше: *{max_bid_count}*\n"
            "Только проекты: *{is_remote_job}*\n"
            "\n"
            "Без премиум: *{skip_premium}*\n"
            "Без персональных: *{skip_personal}*\n"
            "Фильтр заголовка: *{title_filter}*\n"
            "\n"
            "Ключевые слова: *{keywords}*"
        ],
        SETTINGS_MESSAGES.overview_none: ["нет"],
        SETTINGS_MESSAGES.saved: [
            "Сохранено.",
            "Интервал: каждые {poll_interval_minutes} мин.",
            "Рабочие часы: {work_start_hour}:00 – {work_end_hour}:00 (Пн–Пт, Europe/Kyiv)",
        ],
        SETTINGS_MESSAGES.invalid_interval: [
            "Неверный интервал. Введите целое число от 1 до 1440 (минут)."
        ],
        SETTINGS_MESSAGES.invalid_work_hours: [
            "Неверный формат. Пример: *7-19* (начало меньше конца, часы 0–23)."
        ],
        SETTINGS_MESSAGES.keywords_title: ["Ключевые слова заголовков"],
        SETTINGS_MESSAGES.keywords_empty: [
            "Пока пусто. Пустой список = не фильтровать по заголовку."
        ],
        SETTINGS_MESSAGES.keyword_add_prompt: [
            "Введите слово, фразу или несколько через запятую.",
            "Фраза может состоять из нескольких слов. Запятая — разделитель.",
        ],
        SETTINGS_MESSAGES.keyword_delete_prompt: [
            "Введите номера фраз через запятую (например: 1, 3, 5)."
        ],
        SETTINGS_MESSAGES.keyword_invalid: [
            "Неверный ввод. От 2 до 64 символов на фразу, разделитель — запятая."
        ],
        SETTINGS_MESSAGES.keyword_duplicate: ["Такие фразы уже есть в списке."],
        SETTINGS_MESSAGES.keyword_delete_invalid: [
            "Неверные номера. Введите числа из списка через запятую, например: 1, 3, 5."
        ],
        SETTINGS_MESSAGES.keyword_delete_empty: ["Удалять нечего — список пуст."],
        SETTINGS_MESSAGES.keyword_add_button: ["Добавить ➕"],
        SETTINGS_MESSAGES.keyword_delete_button: ["Удалить ➖"],
        SETTINGS_MESSAGES.keyword_limit: [
            "Достигнут лимит: не больше {max_keywords} фраз."
        ],
        SETTINGS_MESSAGES.categories_title: ["Категории проектов"],
        SETTINGS_MESSAGES.categories_empty: [
            "Каталог пуст. Категории подтянутся при старте бота."
        ],
        SETTINGS_MESSAGES.category_add_prompt: [
            "Введите номера через запятую: 10 — всю категорию, 10.1 — только скилл."
        ],
        SETTINGS_MESSAGES.category_delete_prompt: [
            "Введите номера через запятую: 10 — снять категорию, 10.1 — снять скилл."
        ],
        SETTINGS_MESSAGES.category_invalid: [
            "Неверные номера. Категория: 10. Скилл: 10.1. Несколько: 10, 3.1."
        ],
        SETTINGS_MESSAGES.category_unknown: [
            "Нет такой категории или скилла в каталоге. Смотри названия в списке /categories."
        ],
        SETTINGS_MESSAGES.category_duplicate: ["Уже выбрано / уже отслеживается."],
        SETTINGS_MESSAGES.category_delete_invalid: [
            "Неверные номера. Категория: 10. Скилл: 10.1. Несколько: 10, 3.1."
        ],
        SETTINGS_MESSAGES.category_delete_empty: ["Удалять нечего — каталог пуст."],
        SETTINGS_MESSAGES.category_add_button: ["Добавить ➕"],
        SETTINGS_MESSAGES.category_delete_button: ["Удалить ➖"],
        SETTINGS_MESSAGES.category_limit: [
            "Достигнут лимит: не больше {max_categories} категорий."
        ],
        SETTINGS_MESSAGES.category_selected_mark: ["✓"],
        SETTINGS_MESSAGES.category_unselected_mark: ["✗"],
        SETTINGS_MESSAGES.skill_watched_mark: ["✓"],
        SETTINGS_MESSAGES.skill_unwatched_mark: ["✗"],
        SETTINGS_MESSAGES.filters_title: ["Фильтры проектов"],
        SETTINGS_MESSAGES.filters_body: [
            "Откликов меньше: {max_bid_count}\n"
            "Только проекты: {is_remote_job}\n"
            "Без премиум: {skip_premium}\n"
            "Без персональных: {skip_personal}"
        ],
        SETTINGS_MESSAGES.filter_on: ["вкл"],
        SETTINGS_MESSAGES.filter_off: ["выкл"],
        SETTINGS_MESSAGES.filter_bids_button: ["Отклики: <{max_bid_count}"],
        SETTINGS_MESSAGES.filter_remote_button: ["Только проекты: {state}"],
        SETTINGS_MESSAGES.filter_premium_button: ["Без премиум: {state}"],
        SETTINGS_MESSAGES.filter_personal_button: ["Без персональных: {state}"],
        SETTINGS_MESSAGES.max_bid_prompt: [
            "Введите максимальное число откликов (целое, например 35).",
            "Проекты с таким же или большим числом откликов пропускаем.",
            "Сейчас: меньше {max_bid_count}.",
        ],
        SETTINGS_MESSAGES.invalid_max_bid: [
            "Неверное число. Введите целое от 1 до 500."
        ],
        SETTINGS_MESSAGES.jobs_title: ["Запланированные задачи"],
        SETTINGS_MESSAGES.jobs_empty: [
            "Нет запланированных задач. Опрос выключен."
        ],
        SETTINGS_MESSAGES.jobs_item: [
            "{index}. {name}\nкаждые {interval} мин\nследующий запуск: {next_run}"
        ],
        SETTINGS_MESSAGES.jobs_row_label: ["Interval parsing {interval}m"],
        SETTINGS_MESSAGES.jobs_no_next_run: ["нет следующего запуска"],
        SETTINGS_MESSAGES.jobs_cancel_button: ["Остановить ❌"],
        SETTINGS_MESSAGES.jobs_enable_button: ["Включить опрос"],
        SETTINGS_MESSAGES.jobs_cancelled: ["Задача отменена: {name}"],
        SETTINGS_MESSAGES.jobs_enabled: [
            "Опрос включён. Интервал: каждые {poll_interval_minutes} мин."
        ],
        SETTINGS_MESSAGES.jobs_poll_name: ["Опрос FreelanceHunt"],
        SETTINGS_MESSAGES.jobs_cleanup_row: ["Очистка проектов {hour}:00"],
        SETTINGS_MESSAGES.jobs_cleanup_name: ["Очистка проектов"],
        SETTINGS_MESSAGES.auto_scan_enabled: ["Авто сканирование включено."],
        SETTINGS_MESSAGES.auto_scan_disabled: ["Авто сканирование выключено."],
    },
)
