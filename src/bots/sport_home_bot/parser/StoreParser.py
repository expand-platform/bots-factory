from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field, asdict
import requests
import json

from bs4 import BeautifulSoup
from pymongo import UpdateOne

from bots.sport_home_bot.data.BotConfig import BOT_CONFIG

from bots.sport_home_bot.data.StoreSchemes import WebsiteProduct, WebsiteProductScheme
from bots.sport_home_bot.data.websites import WEBSITES
from bots.sport_home_bot.database.mongodb import Database

# ? components
from bots.sport_home_bot.bot.Bot import Bot
from bots.sport_home_bot.database.mongodb import Database

from bot_engine.config.BotConfig import BaseBotConfig, Environment


# Universal store parser
# Inspired by CSVParser
@dataclass
class StoreParser:
    # bot: Bot
    database: Database
    store_name: str

    # _db_products: list[DB_DATA] = field(default_factory=list)
    _db_products: list = field(default_factory=list)
    _existing_products: list = field(default_factory=list)
    
    def remove_query_parameters(self, link: str) -> str:
        """ removes query parameters from a given link """
        if '?' in link:
            return link.split('?', 1)[0]
        return link

    def parse_product_data(self, link: str, website_name: str) -> WebsiteProduct | None:
        """ parses the product depending on a given website using BS4 """
        if "?" in link:
            print(f"⚠️ Link contains query parameters, removing them for consistent parsing: {link}")
            link = self.remove_query_parameters(link)

        
        # scrape a link using BS4 and return a product document
        if website_name == WEBSITES.GYMBEAM:
            title_suffix = " - GymBeam"
            
            response = requests.get(link, timeout=20)
            self.check_404(response.status_code)
            html = self.extract_html(response.text)

            if html is None:
                return None

            soup = BeautifulSoup(html, "html.parser")

            if self.guard_404(soup, response.status_code, link):
                return None

            # write html to a file for debugging
            if BOT_CONFIG.environment == Environment.development:
                self.write_html_to_file(soup)

            # Parse JSON-LD — all product data is in the static HTML, no JS needed
            product_data = self.parse_ld_json(soup, link)
           
            if product_data is None:
                print(f"🔴 Could not find JSON-LD Product node for link: {link}")
                return None

            product_title = product_data.get("name")
            if not product_title:
                print(f"🔴 Product title is missing in JSON-LD for link: {link}")
                return None
            
            if product_title.endswith(title_suffix):
                product_title = product_title[:-len(title_suffix)].strip()
            
            offers = product_data.get("offers", {})
            product_price = offers.get("lowPrice") or offers.get("price") or 0
            availability_url = offers.get("availability", "")
            is_available = availability_url.endswith("InStock")

            print("Parsed product title:", product_title)
            print("🐍 parse_product_data ~ product_price", product_price)
            print("🐍 parse_product_data ~ is_available:", is_available)

            if not is_available:
                print(f"🔴 Product is not in stock: {link}")
                
            print("✅ Data to be stored in MongoDB:")
            print({
                "title": product_title,
                "price": product_price,
                "is_available": is_available,
                "url": link
            })
            return WebsiteProduct(
                title=product_title,
                price=product_price,
                is_available=is_available,
                url=link,
            )

    def add_product_to_db(self, collection_name: str, document: WebsiteProduct):
        """Adds a product to the database using the given link."""
        self.database.add_to_collection(
            collection_name=collection_name, document=asdict(document)
        )

    def does_product_exist_in_db(self, link: str) -> bool:
        """Checks if a product with the given link already exists in the database."""
        existing_product = self.database.find_document(
            collection_name=self.store_name, key=WebsiteProductScheme.url, value=link
        )
        return existing_product is not None

    def delete_product(self, link: str) -> bool:
        """Deletes a product from the database using the given link."""
        result = self.database.remove_from_collection(
            collection_name=self.store_name, key=WebsiteProductScheme.url, value=link
        )
        return result

    def bulk_update_products(self, changed_products: list[WebsiteProduct]):
        """
        Bulk update price and availability for changed products in the database.
        Each WebsiteProduct in changed_products should have .url, .price, .is_available
        """
        update_operations = []

        for product in changed_products:
            update_data = {}
            if hasattr(product, "title"):
                update_data[WebsiteProductScheme.title] = product.title
            if hasattr(product, "price"):
                update_data[WebsiteProductScheme.price] = product.price
            if hasattr(product, "is_available"):
                update_data[WebsiteProductScheme.is_available] = product.is_available
            if update_data:
                update_operations.append(
                    UpdateOne(
                        filter={WebsiteProductScheme.url: product.url},
                        update={"$set": update_data},
                    )
                )
        if update_operations:
            result = self.database.db.get_collection(self.store_name).bulk_write(
                update_operations, ordered=False
            )
            print(f"🟢 Bulk update complete: {result.modified_count} products updated.")
            return result.modified_count
        return 0

    def count_products(self) -> int:
        return self.database.count_documents(collection_name=self.store_name)

    def remove_product(self, url: str) -> None:
        """ remove a product from the database using the given url """
        delete_result = self.database.remove_from_collection(
            collection_name=self.store_name, key=WebsiteProductScheme.url, value=url
        )
        if delete_result:
            print(f"🟢 Successfully removed product with url: {url}")
        else:
            print(f"🔴 Product with url is not found in database: {url}")


    @staticmethod
    def check_404(status) -> None:
        if status == 404:
            print(f"🔴 GymBeam returned 404 for the page!")

    @staticmethod
    def extract_html(response_text: str):
        html = response_text

        if not html:
            print(f"🔴 No product found for this link!")
            return None
        
        return html
    
    def guard_404(self, soup, status_code, link) -> bool:
        page_text = soup.get_text(" ", strip=True)
        page_not_found = (
            "404" in page_text
            and "На жаль сторінка яку ви шукали не існує" in page_text
        )

        if status_code == 404 and page_not_found:
            print(f"🔴 GymBeam page looks like a 404 for link: {link}")
            self.remove_product(link)
            return True

        return False
    
    @staticmethod
    def write_html_to_file(soup):
        date_stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        with open(f"html/gymbeam_{date_stamp}.html", "w", encoding="utf-8") as file:
            file.write(soup.prettify())

    def parse_ld_json(self, soup, link: str) -> Optional[dict]:
        product_data = None

        ld_scripts = soup.find_all("script", type="application/ld+json")
        for script in ld_scripts:
            try:
                if not script.string:
                    continue

                data = json.loads(script.string)
                graph = data.get("@graph", [])
                for node in graph:
                    if node.get("@type") == "Product":
                        product_data = node
                        break
            except (json.JSONDecodeError, AttributeError):
                continue
            if product_data:
                break

        if product_data is None:
            print(f"🔴 Could not find JSON-LD Product node for link: {link}")
            return None

        return product_data

    def find_changed_products(self) -> list[WebsiteProduct]:
        """
        Fetch products from the database (website.gymbeam collection),
        parse their current state from the website, and compare for changes.
        Returns a list of WebsiteProduct objects that have changed.
        """
        db_products = self.database.get(collection_name=WEBSITES.GYMBEAM)
        print("🐍  find_changed_products ~ db_products",db_products)
        changed_products = []

        for db_product in db_products:
            url = db_product.get(WebsiteProductScheme.url)
            if not url:
                continue

            # Parse current product data from website
            current_product = self.parse_product_data(url, WEBSITES.GYMBEAM)
            if current_product is None:
                continue

            # Compare fields
            title_changed = (
                db_product.get(WebsiteProductScheme.title) != current_product.title
            )
            price_changed = int(db_product.get(WebsiteProductScheme.price, 0)) != int(
                current_product.price
            )
            availability_changed = bool(
                db_product.get(WebsiteProductScheme.is_available, True)
            ) != bool(current_product.is_available)

            if title_changed or price_changed or availability_changed:
                changed_products.append(current_product)

        print("🐍 find_changed_products ~ changed_products",changed_products)
        return changed_products
