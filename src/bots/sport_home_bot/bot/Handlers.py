from apscheduler.schedulers.background import BackgroundScheduler

# ? telebot
from telebot import TeleBot
from telebot.types import Message
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# ? engine
from bot_engine.data.Users import *
from bot_engine.config.BotConfig import BaseBotConfig


#? modules
from bots.sport_home_bot.bot.helpers import HandlerHelpers
from bots.sport_home_bot.database.mongodb import Database

# ? parsers
from bots.sport_home_bot.parser.CSVParser import CSVParser
from bots.sport_home_bot.parser.StoreParser import StoreParser
from bots.sport_home_bot.parser.zelart_parser import PrestaShopParser

# ? data
from bots.sport_home_bot.data.messages import messages
from bots.sport_home_bot.bot.Commands import bot_commands
from bots.sport_home_bot.data.websites import WEBSITES


class Handlers:
    def __init__(
        self,
        bot: TeleBot,
        database: Database,
        bot_config: BaseBotConfig,
        helpers: HandlerHelpers,
        scheduler: BackgroundScheduler,
        parser: PrestaShopParser,
        csv_parser: CSVParser,
    ):
        self.messages = messages

        self.bot = bot
        self.db = database
        self.helpers = helpers

        self.bot_config = bot_config

        self.scheduler = scheduler
        self.zelart_parser = parser
        self.csv_parser = csv_parser

        self.access_levels = [
            AccessLevel.USER,
            AccessLevel.ADMIN,
            AccessLevel.SUPER_ADMIN,
        ]

    def setup_command_handlers(self):
        self._setup_start_handler()
        self._add_product_command_chain()
        self._set_time_command_chain()
        self._remove_product_command_chain()

        self.show_parse_keyboard()
        self.reply_to_parse_keyboard()
        
        self._setup_info_handler()
        self._setup_menu_handler()
        self._parse_csv_products()

    def _setup_start_handler(self):
        @self.bot.message_handler(
            commands=[bot_commands.start.name], access_level=self.access_levels
        )
        def send_welcome(message: Message):
            """creates user with USER access_level"""
            user = {
                "chat_id": message.from_user.id,
                "username": message.from_user.username,
                "access_level": AccessLevel.USER,
            }

            self.db.insert_user(user)

            self.bot.send_message(
                message.from_user.id, self.messages.start.format(WEBSITES.ZELART)
            )
            self.helpers.get_info(message)

    def _add_product_command_chain(self):
        access_levels = [AccessLevel.USER, AccessLevel.ADMIN, AccessLevel.SUPER_ADMIN]

        @self.bot.message_handler(
            commands=[bot_commands.add_product.name], access_level=self.access_levels
        )
        def add_product(message: Message):
            """first step of adding product"""
            self.bot.send_message(
                message.from_user.id,
                self.messages.add_product_first_step.format(
                    WEBSITES.ZELART, WEBSITES.GYMBEAM
                ),
            )
            self.bot.register_next_step_handler(message, process_parse_link)

        def process_parse_link(message: Message):
            """adding a product by given link"""
            product_website = WEBSITES.ZELART
            link = ""

            try:
                link = str(message.text)

                if WEBSITES.GYMBEAM in link:
                    product_website = WEBSITES.GYMBEAM
                    print("🛒 Product website: GymBeam")
            except:
                self.bot.send_message(
                    message.from_user.id, self.messages.add_product_second_step_fail
                )
                print(f"Error while parsing the link: {message.text}")
                return

            if product_website == WEBSITES.ZELART:
                try:
                    # ? use old zelart parser
                    if WEBSITES.ZELART in link:
                        product = self.zelart_parser.parse_product(link)

                        if isinstance(product, str) or product is None:
                            self.bot.send_message(
                                message.from_user.id,
                                self.messages.parse_product_not_found,
                            )
                            return

                        self.db.insert_product(product)

                        if product["isHidden"] == True:
                            inStock = "Немає в наявності"
                        elif product["isHidden"] == False:
                            inStock = "Є в наявності"

                        discount_string = ""
                        if product["priceCur"] != product["priceWithDiscount"]:
                            discount_string = (
                                self.messages.optional_discount_string.format(
                                    product["priceWithDiscount"]
                                )
                            )

                        self.bot.send_message(
                            message.from_user.id,
                            self.messages.add_product_second_step.format(
                                link,
                                product["title"],
                                product["priceCur"],
                                discount_string,
                                product["priceSrp"],
                                inStock,
                            ),
                        )

                except:
                    self.bot.send_message(
                        message.from_user.id, self.messages.add_product_second_step_fail
                    )

            else:
                # trying to add a product using universal store parser
                print("Trying to use the universal parser...")
                store_parser = StoreParser(database=self.db, store_name=product_website)

                product_document = store_parser.parse_product_data(
                    link=link, website_name=product_website
                )
                # print("🟢 Parsed product document:", product_document)
                
                if product_document is None:
                    self.bot.send_message(
                        message.from_user.id,
                        self.messages.parse_product_not_found,
                    )
                    return

                # check for duplicates in the database
                is_product_exists = store_parser.does_product_exist_in_db(
                    link=product_document.url
                )

                if is_product_exists:
                    self.bot.send_message(
                        message.from_user.id, self.messages.add_product_duplicate
                    )
                    return

                store_parser.add_product_to_db(
                    collection_name=product_website, document=product_document
                )
                self.bot.send_message(
                    message.from_user.id,
                    self.messages.add_product_success.format(product_website),
                )

    def _set_time_command_chain(self):
        access_levels = [AccessLevel.USER, AccessLevel.ADMIN, AccessLevel.SUPER_ADMIN]

        @self.bot.message_handler(
            commands=[bot_commands.set_time.name], access_level=self.access_levels
        )
        def set_time(message: Message):
            """first step of setting time"""
            parse_time = self.helpers.get_scheduled_parse_time()

            self.bot.send_message(
                message.from_user.id,
                self.messages.set_time_first_step.format(parse_time),
            )
            self.bot.register_next_step_handler(message, set_time_second_step)

        def set_time_second_step(message: Message) -> None:
            """sets check time from given message"""
            time: str = message.text
            hour, minutes = self.helpers.convert_time(time)
            # ? print("🐍 hour / minutes: ",hour, minutes)
            self.helpers.save_time([hour, minutes])

            if hour is None or minutes is None:
                self.bot.send_message(
                    message.chat.id, self.messages.set_time_second_step_fail
                )
            else:
                self.helpers.schedule_parse_time(hour, minutes)
                minutes = self.helpers.format_minutes(minutes)

                self.bot.send_message(
                    message.chat.id,
                    self.messages.set_time_second_step_success.format(hour, minutes),
                )

    def _remove_product_command_chain(self):
        @self.bot.message_handler(
            commands=[bot_commands.remove_product.name], access_level=self.access_levels
        )
        def remove_product(message: Message):
            """first step of removing product"""
            self.bot.send_message(
                message.from_user.id, self.messages.remove_product_first_step
            )
            self.bot.register_next_step_handler(message, remove_product_second_step)

        def remove_product_second_step(message: Message):
            """second step of removing product"""
            link = message.text

            if link is None:
                self.bot.send_message(
                    message.chat.id, self.messages.remove_product_missing_link
                )
                return

            if WEBSITES.GYMBEAM in link:
                # use new universal store
                delete_result = StoreParser(
                    database=self.db, store_name=WEBSITES.GYMBEAM
                ).delete_product(link=link)
                
                if delete_result:
                    self.bot.send_message(
                        message.chat.id,
                        self.messages.remove_product_second_step_success.format(link),
                    )
                else: 
                    self.bot.send_message(
                        message.chat.id,
                        self.messages.product_was_removed_already,
                    )

            else:
                # use an old one for zelart
                result = self.db.remove_product_by_url(url=link)

                if result:
                    self.bot.send_message(
                        message.chat.id,
                        self.messages.remove_product_second_step_success.format(link),
                    )

                else:
                    print(f"Can't delete the product by the link: {link}")
                    self.bot.send_message(
                        message.chat.id, self.messages.remove_product_second_step_fail
                    )

    def show_parse_keyboard(self):
        @self.bot.message_handler(
            commands=[bot_commands.parse.name], access_level=self.access_levels
        )
        def parse(message: Message):
            keyboard = InlineKeyboardMarkup()
            keyboard.add(
                InlineKeyboardButton(WEBSITES.ZELART, callback_data=WEBSITES.ZELART),
                InlineKeyboardButton(WEBSITES.GYMBEAM, callback_data=WEBSITES.GYMBEAM),
            )
            self.bot.send_message(
                message.chat.id,
                self.messages.parse_select_website,
                reply_markup=keyboard,
            )

    def reply_to_parse_keyboard(self):
        @self.bot.callback_query_handler(
            func=lambda call: call.data in [WEBSITES.ZELART, WEBSITES.GYMBEAM]
        )
        def handle_parse_callback(call):
            if call.data == WEBSITES.ZELART:
                self.bot.send_message(
                    call.message.chat.id, self.messages.parse_zelart_start
                )
                self.bot.answer_callback_query(call.id, "")
                self.helpers.parse_zelart_products(chat_id=call.message.chat.id)
            elif call.data == WEBSITES.GYMBEAM:
                self.bot.send_message(
                    call.message.chat.id, self.messages.parse_gymbeam_start
                )
                self.bot.answer_callback_query(call.id, "")
                self.helpers.parse_gymbeam_products(chat_id=call.message.chat.id)

    def _setup_info_handler(self):
        @self.bot.message_handler(
            commands=[bot_commands.info.name], access_level=self.access_levels
        )
        def get_info(message: Message):
            self.bot.send_message(message.from_user.id, self.messages.info)
            self.helpers.get_info(message)

    def _setup_menu_handler(self):
        @self.bot.message_handler(
            commands=[bot_commands.menu.name], access_level=self.access_levels
        )
        def get_help(message: Message):
            self.bot.send_message(message.from_user.id, self.messages.help)

    def _parse_csv_products(self):
        @self.bot.message_handler(
            commands=[bot_commands.parse_csv.name], access_level=self.access_levels
        )
        def check_csv(message: Message):
            """creates user with USER access_level"""
            self.helpers.parse_csv(chat_id=message.chat.id)
