from time import sleep
from typing import Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed


from apscheduler.schedulers.background import BackgroundScheduler
from pymongo import UpdateOne

from telebot import TeleBot
from telebot.types import Message
from telebot.apihelper import ApiException

#? data
from bot_engine.config.BotConfig import BaseBotConfig, Environment
from bots.sport_home_bot.data.Bot import ParseMode
from bots.sport_home_bot.data.CSVSchemes import ChangedCSVProduct
from bots.sport_home_bot.data.StoreSchemes import WebsiteProductScheme
from bots.sport_home_bot.data.ZelartParserSchemes import ZelartWebsiteProduct, ZelartWebsiteProductScheme, ZelartProductDB, ZelartProductDBScheme
from bots.sport_home_bot.data.messages import messages
from bots.sport_home_bot.data.dataclass import FIELDS
from bots.sport_home_bot.data.BotConfig import FALLBACK_CHAT_ID

from bots.sport_home_bot.data.websites import WEBSITES
from bots.sport_home_bot.database.mongodb import Database, DB_COLLECTIONS, STATS_DOCUMENT
from bots.sport_home_bot.parser.CSVParser import CELL_LINK_FORMAT, CSVParser
from bots.sport_home_bot.parser.StoreParser import StoreParser
from bots.sport_home_bot.parser.zelart_parser import PrestaShopParser




class HandlerHelpers:
    def __init__(self, bot: TeleBot, database: Database, bot_config: BaseBotConfig, scheduler: BackgroundScheduler, parser: PrestaShopParser, csv_parser: CSVParser):
        self.SLEEP_TIME = 1  
        
        self.bot_config = bot_config
        
        self.db = database
        self.bot = bot
        self.scheduler = scheduler
        
        self.zelart_parser = parser
        self.csv_parser = csv_parser
        
        self._messages = messages
        
    def schedule_parse_time(self, hour: int = 19, minute: int = 0) -> None:
        self.scheduler.remove_all_jobs()

        if self.bot_config.environment == Environment.production:
            if hour >= 3:
                hour -= 3
            else:
                hour = 24 + (hour - 3)

        self.scheduler.add_job(
            func=self.parse_csv,
            trigger='cron',
            args=[FALLBACK_CHAT_ID],
            hour=hour,
            minute=minute
        )
        self.scheduler.add_job(
            func=self.parse_gymbeam_products,
            trigger='cron',
            args=[FALLBACK_CHAT_ID],
            hour=hour,
            minute=minute+1
        )
        self.scheduler.add_job(
            func=self.parse_zelart_products,
            trigger='cron',
            args=[FALLBACK_CHAT_ID],
            hour=hour,
            minute=minute+2
        )
        #? print(scheduler.get_jobs())
        print(f"🟢 Products check will start at {hour}:{minute}")
        

    def edit_progress_message(self, chat_id: int, message_id: int, counter_value: int, products_count: int):
        try:
            self.bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=messages.parse_progress_bar.format(counter_value, products_count)
            )
        except ApiException as e:
            if e.result.status_code == 429:
                retry_after = int(e.result.json()['parameters']['retry_after'])
                print(f"🐍 retry_after {retry_after} seconds...")
                sleep(retry_after)
                
                self.bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=messages.parse_progress_bar.format(counter_value, products_count)
                )

    def fetch_product(self, db_product: ZelartProductDB) -> Tuple[ZelartProductDB, ZelartWebsiteProduct]:
        url: str = db_product[ZelartProductDBScheme.url]
        product: ZelartWebsiteProduct = self.zelart_parser.scrape_product_info(url)
        return db_product, product


    def parse_gymbeam_products(self, chat_id: int = FALLBACK_CHAT_ID):
        print("🐍 Parsing gymbeam products...")
        store_parser = StoreParser(database=self.db, store_name=WEBSITES.GYMBEAM)
        changed_products = store_parser.find_changed_products()

        PRODUCTS_IN_ONE_MESSAGE = 8
        bot_messages = []

        if not changed_products:
            self.bot.send_message(chat_id, messages.scheduler_parse_string_no_changes.format(WEBSITES.GYMBEAM))
            return

        for product in changed_products:
            message = messages.scheduler_parse_string_start.format(product.title, product.url)

            db_product = self.db.find_document(
                collection_name=WEBSITES.GYMBEAM,
                key="url",
                value=product.url
            )
            # print("🐍 File: bot/helpers.py | Line: 126 | parse_gymbeam_products ~ db_product",db_product)
            old_price = db_product.get(WebsiteProductScheme.price) if db_product else None
            old_availability = db_product.get(WebsiteProductScheme.is_available) if db_product else None

            # Show price section only if changed
            if old_price is not None and old_price != product.price:
                price_sign = "🔼" if product.price > old_price else "🔽"
                message += messages.scheduler_parse_string_add.format(
                    f"ціна",
                    str(int(old_price)) + " грн",
                    str(int(product.price)) + f" грн {price_sign}"
                )

            # Show availability section only if changed
            if old_availability is not None and bool(old_availability) != bool(product.is_available):
                message += messages.scheduler_parse_string_add.format(
                    "наявнiсть",
                    "✅" if old_availability else "❌",
                    "✅" if product.is_available else "❌"
                )

            # If no changes detected, skip message
            if message == messages.scheduler_parse_string_start.format(product.title, product.url):
                print("➖ changed only title or other minor changes, skipping message output for product:", product.url)
                message += "➖ {} - змінилась лише назва".format(product.title)

            bot_messages.append(message)

            if len(bot_messages) >= PRODUCTS_IN_ONE_MESSAGE:
                self.bot.send_message(chat_id, text="\n\n".join(bot_messages), parse_mode=ParseMode.markdown, disable_web_page_preview=True)
                sleep(self.SLEEP_TIME)
                bot_messages = []
                
        print("bot_messages: ", bot_messages)

        if bot_messages:
            self.bot.send_message(chat_id, text="\n\n".join(bot_messages), parse_mode=ParseMode.markdown, disable_web_page_preview=True)

        if changed_products:
            store_parser.bulk_update_products(changed_products)
            self.bot.send_message(chat_id, messages.parse_final.format(WEBSITES.GYMBEAM))
        else:
            self.bot.send_message(chat_id, messages.scheduler_parse_string_no_changes.format(WEBSITES.GYMBEAM))


    def parse_zelart_products(self, chat_id: int = FALLBACK_CHAT_ID):
        """ check all products in DB, compares them with website products and updates them in DB  """
        self.zelart_parser.login()
        
        PRODUCTS_IN_ONE_MESSAGE = 8
        MAX_PARSE_THREADS = 3
        
        are_products_changed = False
        progress_counter = 0
        bot_messages = []
        update_operations: list[UpdateOne] = []
        
        db_products: list[ZelartProductDB] = self.db.get_products()
        products_count: int = len(db_products)
        
        self.bot.send_message(chat_id=chat_id, text=messages.parse_start_parsing)
        progress_message = self.bot.send_message(chat_id=chat_id, text=messages.parse_progress_bar.format(progress_counter, products_count))
        
        with ThreadPoolExecutor(max_workers=MAX_PARSE_THREADS) as executor:
            future_to_product = {executor.submit(self.fetch_product, product): product for product in db_products}
            
            for future in as_completed(future_to_product):
                progress_counter += 1
                                            
                if progress_counter % 10 == 0 or progress_counter == products_count:
                    self.edit_progress_message(chat_id, progress_message.id, progress_counter, products_count)
                
                db_product, website_product = future.result()
                url: str = db_product[ZelartProductDBScheme.url]
                
                #? Remove product if not exists
                if isinstance(website_product, str) or website_product is None or db_product[ZelartProductDBScheme.priceCur] == 0 or website_product[ZelartWebsiteProductScheme.priceCur] == 0:
                    self.handle_removed_product(chat_id, url)
                    are_products_changed = True
                    continue

                update_data, bot_message = self.handle_changed_product(db_product, website_product, url)
                
                if update_data and bot_message:
                    are_products_changed = True
                    update_operations.append(UpdateOne(
                        filter={ZelartProductDBScheme.url: url}, 
                        update={"$set": update_data}
                        )
                    )
                    bot_messages.append(bot_message)
                    
                    if len(bot_messages) >= PRODUCTS_IN_ONE_MESSAGE:
                        self.bot.send_message(chat_id, text="".join(bot_messages), parse_mode=ParseMode.markdown, disable_web_page_preview=True)
                        bot_messages = []
                
        if bot_messages:
            self.bot.send_message(chat_id, text="".join(bot_messages), parse_mode=ParseMode.markdown, disable_web_page_preview=True)
                
        if update_operations:
            try:
                result = self.db.products_collection.bulk_write(update_operations, ordered=False)
                print(f"🟢 Bulk update complete: {result.modified_count} документов обновлено.")
            except Exception as e:
                print(f"🔴 Ошибка при bulk_write: {e}")

        self._notify_final_status(chat_id, are_products_changed)


    def handle_changed_product(self, db_product: ZelartProductDB, website_product: ZelartWebsiteProduct, link: str) -> Tuple[dict, str]:
        update_product_data = {}
        bot_message = ""
        
        for key in (ZelartWebsiteProductScheme.priceCur, ZelartWebsiteProductScheme.priceWithDiscount, ZelartWebsiteProductScheme.priceSrp, ZelartWebsiteProductScheme.isHidden):
            if website_product[key] != db_product[key]:
                #? Один принт - один ключ (смотри FIELDS)
                print(f"➕ product has changed")
                bot_message += messages.scheduler_parse_string_start.format(website_product[ZelartWebsiteProductScheme.title], link)

                field = FIELDS.get(key)

                if not field:
                    continue

                key_name = field.display_name
                old_value = field.format_func(db_product[key])
                new_value = field.format_func(website_product[key])

                if field.unit and key != ZelartWebsiteProductScheme.isHidden:
                    old_value += f" {field.unit}"
                    new_value += f" {field.unit}"

                update_product_data[key] = website_product[key]

                bot_message += messages.scheduler_parse_string_add.format(key_name, old_value, new_value)
            else:
                print(f"➖ product has not changed")
        
        return update_product_data, bot_message

    
    def handle_removed_product(self, chat_id: int, url: str) -> None:
        delete_result = self.db.remove_product_by_url(url)
        
        if delete_result:
            print("🐍 delete_result",delete_result)
            self.bot.send_message(chat_id, messages.parse_product_was_removed.format(url))
            sleep(self.SLEEP_TIME)


    def increase_products_tracked(self) -> None:
        products_tracked = self.db.get_products_tracked_stats()
        self.db.update_one_document(collection_name=DB_COLLECTIONS.stats, key=STATS_DOCUMENT.products_tracked, value=products_tracked+1)


    def _notify_final_status(self, chat_id: int, all_products_change_status: bool) -> None:
        if not all_products_change_status:
            self.bot.send_message(chat_id, text=messages.scheduler_parse_string_no_changes.format(WEBSITES.ZELART))
            sleep(self.SLEEP_TIME)

        else:
            self.bot.send_message(chat_id, text=messages.parse_final.format(WEBSITES.ZELART))
            sleep(self.SLEEP_TIME)

        
    def save_time(self, time: list[int]):
        """ saves time to DB """
        self.db.update_one_document(key="parse_time", value=time)


    def format_minutes(self, minutes: int) -> str:
        """Formats minutes as a 2-digit string (e.g. 0 → '00', 5 → '05')"""
        return f"{minutes:02}"


    def convert_time(self, time: str = "") -> list[int] | list[None]:
        """ converts string into list of integers """
        if ":" in time:
            return list(map(int, time.split(":")))
        return [None, None] 


    def get_scheduled_parse_time(self) -> str:
        hours, minutes = self.db.get_parse_time()
        minutes = self.format_minutes(minutes)
        return f"{hours}:{minutes}"
    
    
    def calculate_manual_check_time(self, all_product_count) -> int:
        PRODUCT_CHECK_TIME = 0.5 # minutes
        
        minutes_saved = round((all_product_count)*PRODUCT_CHECK_TIME)
        hours_saved = round(minutes_saved / 60)
        
        return hours_saved
    

    def get_info(self, message: Message):
        zelart_product_count = self.db.get_products_count()
        # print("🐍 get_info ~ zelart_product_count: " ,zelart_product_count)
        csv_products = self.csv_parser.count_products()
        # print("🐍 get_info ~ csv_products: " ,csv_products)
        gymbeam_product_count = StoreParser(database=self.db, store_name=WEBSITES.GYMBEAM).count_products()
        # print("🐍 get_info ~ gymbeam_product_count: " ,gymbeam_product_count)
        
        all_products = zelart_product_count + csv_products + gymbeam_product_count
        
        scheduled_parse_time = self.get_scheduled_parse_time()
        
        info_message = messages.info_string.format(zelart_product_count, gymbeam_product_count, csv_products, scheduled_parse_time, all_products)

        self.bot.send_message(message.chat.id, info_message, parse_mode="Markdown", disable_web_page_preview=True)


    def split_long_message(self, message_text: str, chat_id: int = FALLBACK_CHAT_ID, items_in_message: int = 10) -> None:
        """
        Разбивает текст по товарам (каждый товар с новой строки) и отправляет блоками по chunk_size товаров.
        """
        separator = "\n\n"
        items = message_text.strip().split(separator)
        
        for i in range(0, len(items), items_in_message):
            chunk = items[i:i + items_in_message]
            chunk_text = separator.join(chunk)
            
            self.bot.send_message(chat_id=chat_id, text=chunk_text, parse_mode=ParseMode.markdown, disable_web_page_preview=True)
            sleep(1.1)
            
        

    def parse_csv(self, chat_id: int = FALLBACK_CHAT_ID):
        self.bot.send_message(chat_id=chat_id, text=self._messages.parse_csv_start)

        length = self.csv_parser.count_products()
        self.bot.send_message(chat_id=chat_id, text=self._messages.parse_csv_count.format(length))
         
        #? first, show messages with important updates,
        #? then, update minor changes in products
        self.update_products(record_minor_changes=False, show_changes=True, chat_id=chat_id)
        self.update_products(record_minor_changes=True, show_changes=False, chat_id=chat_id)
        
         
    def update_products(self, 
            record_minor_changes: bool, 
            show_changes: bool, 
            chat_id: int = FALLBACK_CHAT_ID
        ):
        print(f"🐞 Show minor changes? {record_minor_changes}")
        changed_products = self.display_changed_products(chat_id=chat_id, record_minor_changes=record_minor_changes)
        
        #? if no need to show messages with changes
        if record_minor_changes:
            updateResults = self.csv_parser.save_changed_products(changed_products=changed_products)
            return
        
        #? else, show messages with important updates (price and availability)
        if show_changes:
            added_products = self.display_added_products(chat_id=chat_id)
            removed_products = self.display_deleted_products(chat_id=chat_id)
            
            updateResults = self.csv_parser.save_changed_products(added_products=added_products, removed_products=removed_products, changed_products=changed_products)
            
            if updateResults.upserted == 0 and updateResults.modified == 0 and updateResults.deleted == 0:
                self.bot.send_message(chat_id=chat_id, text=self._messages.parse_csv_not_changed)
            
            else:            
                self.bot.send_message(chat_id=chat_id, text=self._messages.parse_csv_products_changed.format(updateResults.upserted,updateResults.modified,updateResults.deleted), parse_mode=ParseMode.markdown)
            
            
        
        
    def display_added_products(self, chat_id: int = FALLBACK_CHAT_ID) -> list[ChangedCSVProduct]:
        #? show added products
        added_products: list[ChangedCSVProduct] = self.csv_parser.get_added_products()
        
        if added_products:
            message_text = messages.parse_csv_new_added_title
            
            for product in added_products:
                # print("➕ product added: ", product)
                message_text += messages.parse_csv_new_added_product.format(product.title, self.format_price(product.price), self.csv_parser.url + CELL_LINK_FORMAT.format(product.row))
                    
            self.split_long_message(message_text=message_text, chat_id=chat_id)
            
        return added_products
        
        
        
    def display_deleted_products(self, chat_id: int = FALLBACK_CHAT_ID) -> list[ChangedCSVProduct]:
        #? show added products
        removed_products: list[ChangedCSVProduct] = self.csv_parser.get_removed_products()
        
        if removed_products:
            message_text = messages.parse_csv_removed_products_title
            
            for product in removed_products:
                # print("➖ removed product: ", product)
                message_text += messages.parse_csv_removed_product.format(product.title, self.format_price(product.price))
                
            self.split_long_message(message_text=message_text, chat_id=chat_id)
            
        return removed_products
        
        
    def display_changed_products(self, record_minor_changes: bool, chat_id: int = FALLBACK_CHAT_ID) -> list[ChangedCSVProduct]:
        """ show changed products """
        #? record_minor_changes controls whether to show minor row changes like changed row number to user
         
        changed_products: list[ChangedCSVProduct] = self.csv_parser.get_changed_products(record_minor_changes)
        # print("🐍 changed_products",changed_products)
        
        if changed_products and not record_minor_changes:
            message_text = messages.parse_csv_changed_products_title
            
            for product in changed_products:
                # print("🟡 changed product",product)
                #? if they were only moved up or down - skip them in message output
                if product.new_row and not product.new_price and not product.new_is_available and not product.new_title:
                    print(f"skipping the product, because only row changed: {product.new_row}")
                    continue
                
                message_text += messages.parse_csv_changed_product_title.format(product.title)
                
                if product.new_price:
                    price_sign = "🔼"
                    price_text = messages.parse_csv_changed_price_up
                    
                    if product.new_price < product.price:
                        price_sign = "🔽"
                        price_text = messages.parse_csv_changed_price_down

                    message_text += messages.parse_csv_changed_product_price_change.format(price_sign, price_text, self.format_price(product.price), self.format_price(product.new_price))
                    
                if product.new_is_available is not None:
                    new_availability_sign = self.get_availability_sign(product.new_is_available)
                    availability_text = self.get_availability_text(product.new_is_available)
                    message_text += messages.parse_csv_changed_product_availability_change.format(new_availability_sign, availability_text)
                
                #? title change (rare, stil possible)
                if product.new_title:
                    message_text += messages.parse_csv_changed_product_title_change.format(product.title, product.new_title)
                    
                message_text += messages.parse_csv_changed_product_product_code.format(self.csv_parser.url + CELL_LINK_FORMAT.format(product.row), product.product_code)
                message_text += "\n"
        
            self.split_long_message(message_text=message_text, chat_id=chat_id)
            
        return changed_products

    
    def get_availability_sign(self, value: bool) -> str:
        return "❌" if value==False else "✅"
    
    
    def get_availability_text(self, value: bool) -> str:
        return "Товар знятий з продажу" if value==False else "Товар знову в наявностi"
    
    
    def get_chat_id_or_fallback(self, message: Message) -> int:
        chat_id = FALLBACK_CHAT_ID
        
        if message:
            chat_id = message.chat.id
        
        return chat_id
    
    def format_price(self, price: float) -> str:
        if price == int(price):
            return str(int(price))
        return str(price)