from dataclasses import dataclass

@dataclass
class BotMessages:
    #? /start
    start: str = "Привіт! Я бот для парсингу {}"
    #? /add
    add_product_first_step: str = "Введи посилання на товар iз сайту {} або {}"
    add_product_second_step: str = "➕ Тепер я слiдкую за товаром:\n{}\n\n- Назва: {}\n- Оптова ціна: {}\n{}- Рекомендована роздрібна ціна: {} грн\n- Наявність: {}"
    add_product_second_step_fail: str = "Ой! Сталася помилка, перевір посилання та спробуй ще раз."
    optional_discount_string: str = "- Оптова ціна зі знижкою: {} грн\n"
    add_product_success: str = "✅ Окей, тепер я слідкую за цим товаром iз сайту {}!"
    add_product_duplicate: str = "🙉 А я вже й до цього слiдкував за цим товаром!"
    
    #? /time
    set_time_first_step: str = "О котрiй менi краще перевiряти товари?\n\nЗараз це {}"
    set_time_second_step_fail: str = "Перевiр формат вводу! Повинно бути два числа з двукрапкою: 19:00, 20:00...\n\nЗапусти команду /time ще раз та введи час у потрiбному форматi"
    set_time_second_step_success: str = "Добре, заводжу годинник на {}:{}!\n\nЧекай апдейти по товарам ⭐"
    
    #? /remove
    remove_product_first_step: str = "🔗 Вiдправ посилання на продукт, який хочеш видалити"
    remove_product_second_step_success: str = "👌 Добре, товар {} бiльше не вiдслiдковується"
    product_was_removed_already: str = "⚠️ Цього товару не було в моїй базi даних або він вже був видалений раніше"
    remove_product_second_step_fail: str = "Я не змiг дiстати iнфу по цьому товару, вибач 😭"
    remove_product_missing_link: str = "⚠️ Ууупс, щось не так з посиланням. Перевiр, чи воно правильне та спробуй ще раз."
    
    #? /info
    info: str = "👷‍♂️ Звiт про роботу"
    #! Измерять по времени: 2.5-3м * к-во товаров * к-во запусков команды
    info_string: str = "1. Я слідкую за *{} товарами* сайту zelart.com.ua 🔍\n2. Я моніторю *{} товарів* сайту gymbeam.ua 👓\n3. Я моніторю [таблицю](https://docs.google.com/spreadsheets/d/1JQL90E3yQBiQNYnaqVEURHuOi6R_OHGfmQaOJ6nqWzI/) Generation Fitness зi *{} товарами*\n4. Я присилаю тобі оновлення о *{}* ⌚\n5. Всього в моїй базі *{}* товарів"
    help: str = f"⭐ Всі команди бота\n\n/start - Старт\n/add - Додати товар\n/remove - Видалити товар\n/info - Звіт про роботу\n/time - Задати час парсингу"
    
    #? /parse
    parse_select_website: str = "⭐ Який сайт будемо парсити?"
    parse_zelart_start: str = "👌 Окей, парсимо Zelart!"
    parse_gymbeam_start: str = "👌 Окей, парсимо GymBeam!"
    
    parse_start_parsing: str = "✅ Прийшов час перевiрити товари на сайтi...\n\nЦе займе хвилинку-двi. Я сповiщу по завершенню!"
    parse_progress_bar: str = "Перевiряю {} з {} товарiв..."
    
    scheduler_parse_string_start: str = "*{}*\n🔗 [На сайтi]({})\n\n"
    scheduler_parse_string_add: str = "Змінилась {}:\nБуло: *{}*\nСтало: *{}*\n\n"
    

    parse_product_not_found: str = "❌ Товару немає на сайтi або вiн видалений. Перевiр посилання та спробуй ще раз."
    parse_product_not_available: str = "❌ Товару немає в наявностi"
    parse_product_was_removed: str = "🗑 Товар бiльше не iснує, тому вiн видалений з бази даних:\n{}"

    scheduler_parse_string_no_changes: str = "🤙 Я все перевiрив! Товари на сайтi {} не змінились"
    parse_final: str = "🕵️‍♂️ Я перевiрив всi товари! Бiльше нiяких змiн на сайтi {}"
    
    #? parse_csv
    parse_csv_start: str = "👀 Давай подивимось, що змiнилось у прайсi Generation Fitness..."
    parse_csv_count: str = "🎯 Бачу {} товари в Google-таблицi.."
    parse_csv_products_changed: str = "✅ Додано: *{}* товарiв\n\n⚠Змiнено: *{}* товарiв\n\n🧹Видалено: *{}* товарiв"
    parse_csv_not_changed: str = "✅ Я перевiрив таблицю! Змiн у товарах немає"

    parse_csv_new_added_title: str = "Новi товари:\n\n"
    parse_csv_new_added_product: str = "➕ {}: *{} грн*\n[В таблицi]({})\n\n"
    
    parse_csv_removed_products_title: str = "Цi товари видалили з таблицi:\n\n"
    parse_csv_removed_product: str = "➖ {}: *{} грн*\n\n"
    
    parse_csv_changed_products_title: str = "Змiни у товарах:\n\n"
    parse_csv_changed_product_title: str = "*{}:*\n"
    parse_csv_changed_product_price_change: str = "{} Цiна {} iз {} грн до {} грн\n"
    parse_csv_changed_product_availability_change: str = "{} {}\n"
    parse_csv_changed_product_title_change: str = "- Назва товару змiнилась iз {} на {}\n"
    parse_csv_changed_product_product_code: str = "[В таблицi]({}) | Код: *{}*\n"
    parse_csv_changed_price_up: str = "виросла"
    parse_csv_changed_price_down: str = "впала"
    

""" 

Змiни у товарах:

{oldTitle}:
🔼🔽 Цiна зросла / впала: з {oldPrice} до {newPrice}
❌✅ Наявнiсть змiнилась з {oldIsAvailable} до {newIsAvailable}
👀 Назва товару змiнилась з {oldTitle} до {newTitle}
Код для пошуку: {product_code}


"""


messages = BotMessages()