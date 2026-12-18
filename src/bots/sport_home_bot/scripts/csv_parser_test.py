# ? constants
from bots.sport_home_bot.parser.CSVParser import CSVParser

# ? data
from bots.sport_home_bot.data.BotConfig import BOT_CONFIG
from bots.sport_home_bot.parser.CSVParser import CSV_URL_PRODUCTION, CSV_URL_TEST

# ? bot engine
from bots.sport_home_bot.database.mongodb import Database

db = Database(bot_config=BOT_CONFIG)
csv_url = CSV_URL_PRODUCTION

csv_parser = CSVParser(database=db, url=csv_url)
count = len(csv_parser.get_csv_products())

print(f"Count of products: {count}")

changed_products = csv_parser.get_changed_products()
print(f"Count of changed products: {len(changed_products)}")

# for product in changed_products:
#     print(product)
#     print("-" * 100)

