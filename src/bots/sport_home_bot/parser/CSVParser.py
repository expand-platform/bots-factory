import math
from typing import Optional
import pandas as pd
from dataclasses import dataclass, field

from pymongo import UpdateOne

# ? bot
from bot_engine.config.BotConfig import Environment
from bot_engine.data.Database import DB_COLLECTIONS, DB_DATA
from bots.sport_home_bot.bot.Bot import Bot
from bots.sport_home_bot.data.CSVSchemes import (
    CSVProduct,
    CSVDict,
    CSVProductScheme,
    DBUpdateResult,
    ChangedCSVProduct,
    DatabaseDict,
    GoogleSheetScheme,
    ProductsChangeType,
)
from bots.sport_home_bot.database.mongodb import Database

CSV_URL_PRODUCTION = "https://docs.google.com/spreadsheets/d/1JQL90E3yQBiQNYnaqVEURHuOi6R_OHGfmQaOJ6nqWzI/"
CSV_URL_TEST = "https://docs.google.com/spreadsheets/d/1TLyVI2qzSs49nRHzQDAMYOl48DuexyqOkQf3kIlgKZs/"

EXPORT_FORMAT = "export?format=csv&gid=0"
CELL_LINK_FORMAT = "edit?gid=0#gid=0&range=A{}"

ROW_SHIFT = 3
SHEET_ERROR_PREFIX = "#"
EMPTY_PRICE_TOKENS = {"", "nan", "none", "-", "—"}


@dataclass
class CSVParser:
    url: str
    database: Database

    def get_csv_products(self, header: int = 1) -> list[CSVProduct]:
        """returns products from CSV"""

        dataframe = pd.read_csv(self.url + EXPORT_FORMAT, header=header)
        csv_products = dataframe.to_dict(orient="records")
        # print("🐍 csv_products: ",csv_products)
        dataclass_products: list[CSVProduct] = []

        #! {'Unnamed: 0': 523089, 'назва': 'Лижний тренажер Generation Fitness', 'категорія': 'Лижні тренажери', 'наявність': 'є в наявності', 'USD': '619,0', 'UAH': '25999', 'знижка партнера': '25%', 'строк відправки': '1 день', '42': nan}
        #! Подняли код на строку выше, не сочетаются теперь данные

        for index, product in enumerate(csv_products):
            row = index + ROW_SHIFT
            new_product = self.csv_dict_to_dataclass(dict=product, row=row)
            # print("🐍 CSV Product (get_csv_products): ", new_product)

            dataclass_products.append(new_product)

        # print("🐍 dataclass_products",dataclass_products)

        return dataclass_products

    def count_products(self) -> int:
        return len(self.get_csv_products())

    def transform_availability(self, plain_text: str) -> bool:
        return plain_text.strip().lower() == "є в наявності"

    @staticmethod
    def is_sheet_formula_error(value: object) -> bool:
        return isinstance(value, str) and value.strip().startswith(SHEET_ERROR_PREFIX)

    def csv_dict_to_dataclass(self, dict: CSVDict, row: int) -> CSVProduct:
        isAvailable = self.transform_availability(dict[GoogleSheetScheme.is_available])

        product_code = dict.get("Unnamed: 0") or dict.get(
            GoogleSheetScheme.product_code
        )
        raw_price = dict[GoogleSheetScheme.price]
        price = self.normalize_price(value=raw_price)

        if self.is_sheet_formula_error(raw_price):
            print(
                f"⚠️ Spreadsheet formula error in UAH at row {row} "
                f"({dict.get(GoogleSheetScheme.title)}): {raw_price!r}, treating price as 0"
            )

        return CSVProduct(
            _id=str(product_code),
            product_code=str(product_code),
            title=dict[GoogleSheetScheme.title],
            price=price,
            is_available=isAvailable,
            row=row,
        )

    def get_db_products(self) -> list[CSVProduct]:
        """Получает продукты из базы данных и преобразует их в dataclass объекты."""
        db_products = list(self.database.csv_products_collection.find({}))

        if self.database.bot_config.environment == Environment.development:
            db_products = list(self.database.test_csv_products_collection.find({}))

        dataclass_products: list[CSVProduct] = []

        for product in db_products:
            new_product = CSVProduct(
                _id=product[CSVProductScheme._id],
                title=product[CSVProductScheme.title],
                price=product[CSVProductScheme.price],
                product_code=product[CSVProductScheme.product_code],
                is_available=product[CSVProductScheme.is_available],
                row=product[CSVProductScheme.row],
            )

            # if new_product.title == "Орбітрек Generation Fitness Alvaro":
            #     print("Орбітрек Generation Fitness Alvaro (from DB)", new_product)

            dataclass_products.append(new_product)

        return dataclass_products

    def get_changed_product_ids(
        self, change_type: str = ProductsChangeType.added
    ) -> set[str]:
        existing_products = self.get_db_products()
        new_products = self.get_csv_products()

        existing_ids = {product._id for product in existing_products}
        new_ids = {product._id for product in new_products}

        if change_type == ProductsChangeType.removed:
            return existing_ids - new_ids

        return new_ids - existing_ids

    def get_added_products(self) -> list[ChangedCSVProduct]:
        new_products = self.get_csv_products()
        added_products: list[ChangedCSVProduct] = []
        new_ids = self.get_changed_product_ids()
        print("🟢 Products added:", len(new_ids))

        for product in new_products:
            if product._id in new_ids:
                added_products.append(
                    ChangedCSVProduct(
                        _id=product._id,
                        product_code=product._id,
                        title=product.title,
                        price=product.price,
                        is_available=product.is_available,
                        row=product.row,
                    )
                )
        return added_products

    def get_removed_products(self) -> list[ChangedCSVProduct]:
        existing_products = self.get_db_products()
        removed_products: list[ChangedCSVProduct] = []
        removed_ids = self.get_changed_product_ids(
            change_type=ProductsChangeType.removed
        )
        print("🔴 Products removed:", len(removed_ids))

        for product in existing_products:
            if product._id in removed_ids:
                removed_products.append(
                    ChangedCSVProduct(
                        _id=product._id,
                        product_code=product._id,
                        title=product.title,
                        price=product.price,
                        is_available=product.is_available,
                        row=product.row,
                    )
                )
        return removed_products

    def save_changed_products(
        self,
        added_products: Optional[list[ChangedCSVProduct]] = None,
        changed_products: Optional[list[ChangedCSVProduct]] = None,
        removed_products: Optional[list[ChangedCSVProduct]] = None,
    ) -> DBUpdateResult:
        """Сохраняет добавленные и изменённые товары, удаляет удалённые."""
        update_operations: list[UpdateOne] = []
        result = None
        deleted_count = 0

        # ? dynamicaly choose products collection
        products_collection = (
            self.database.test_csv_products_collection
            if self.database.bot_config.environment == Environment.development
            else self.database.csv_products_collection
        )

        if added_products:
            for product in added_products:
                update_operations.append(
                    UpdateOne(
                        filter={CSVProductScheme._id: product._id},
                        update={
                            "$set": {
                                CSVProductScheme.product_code: product.product_code,
                                CSVProductScheme.title: product.title,
                                CSVProductScheme.price: product.price,
                                CSVProductScheme.is_available: product.is_available,
                                CSVProductScheme.row: product.row,
                            }
                        },
                        upsert=True,
                    )
                )

        if changed_products:
            # print("🐍 if changed_products:", changed_products)
            for product in changed_products:
                # print("🐍 changed product:", product)
                update_operations.append(
                    UpdateOne(
                        filter={CSVProductScheme._id: product._id},
                        update={
                            "$set": {
                                CSVProductScheme.product_code: product.product_code,
                                CSVProductScheme.title: (
                                    product.new_title
                                    if product.new_title is not None
                                    else product.title
                                ),
                                CSVProductScheme.price: (
                                    product.new_price
                                    if product.new_price is not None
                                    else product.price
                                ),
                                CSVProductScheme.is_available: (
                                    product.new_is_available
                                    if product.new_is_available is not None
                                    else product.is_available
                                ),
                                CSVProductScheme.row: (
                                    product.new_row
                                    if product.new_row is not None
                                    else product.row
                                ),
                            }
                        },
                        upsert=True,
                    )
                )
                # print("🐍 update_operations:", update_operations)

        if removed_products:
            removed_ids = [p._id for p in removed_products]
            deleted = products_collection.delete_many(
                {CSVProductScheme._id: {"$in": removed_ids}}
            )
            deleted_count = deleted.deleted_count
            print(f"🔴 Deleted: {deleted_count}")

        if update_operations:
            result = products_collection.bulk_write(update_operations)
            print(
                f"🟢 Upserted: {result.upserted_count}\n🟡 Modified: {result.modified_count}"
            )

        return DBUpdateResult(
            upserted=result.upserted_count if result else 0,
            modified=result.modified_count if result else 0,
            deleted=deleted_count or 0,
        )

    def get_changed_products(
        self, record_minor_changes: bool = False
    ) -> list[ChangedCSVProduct]:
        """Возвращает список товаров, у которых реально изменились поля (title, price, availability, row)."""
        existing_products = self.get_db_products()
        new_products = self.get_csv_products()

        existing_dict: dict[str, CSVProduct] = {p._id: p for p in existing_products}
        changed_products: list[ChangedCSVProduct] = []

        for new_product in new_products:
            product_id = new_product._id
            old_product = existing_dict.get(product_id)

            if not old_product:
                continue

            old_title = (old_product.title or "").strip()
            new_title = (new_product.title or "").strip()

            old_price = int(old_product.price)
            new_price = int(new_product.price)

            old_is_available = bool(old_product.is_available)
            new_is_available = bool(new_product.is_available)

            old_row = old_product.row
            new_row = new_product.row

            title_changed = old_title != new_title
            price_changed = not math.isclose(old_price, new_price, rel_tol=1e-9)
            availability_changed = old_is_available != new_is_available
            row_changed = old_row != new_row

            changes_in_product = (
                [title_changed, price_changed, availability_changed, row_changed]
                if record_minor_changes
                else [title_changed, price_changed, availability_changed]
            )

            if any(changes_in_product):
                # print("🐍 title_changed: ",title_changed)
                # print("🐍 price_changed: ",price_changed)
                # print("🐍 availability_changed: ",availability_changed)
                # # print("🐍 row_changed: ",row_changed)
                # print("🐍 new_product: ",new_product)
                # print("🐍 old_product: ",old_product)

                changed_product = ChangedCSVProduct(
                    _id=product_id,
                    product_code=new_product.product_code,
                    title=old_product.title,
                    price=old_product.price,
                    is_available=old_product.is_available,
                    row=old_product.row,
                    new_title=new_product.title if title_changed else None,
                    new_price=new_product.price if price_changed else None,
                    new_is_available=(
                        new_product.is_available if availability_changed else None
                    ),
                    new_row=new_product.row if row_changed else None,
                )
                # print("🐍 changed_product before sending: ",changed_product)

                changed_products.append(changed_product)

        print(f"🟠 Changed products count: {len(changed_products)}")
        return changed_products

    def normalize_price(self, value: str | int | float) -> int:
        """Нормализует цену — округляет до целого числа и безопасно обрабатывает NaN / ошибки формул."""
        if isinstance(value, (int, float)):
            if isinstance(value, float) and math.isnan(value):
                return 0
            return int(round(value))

        if isinstance(value, str):
            cleaned = value.strip().replace(",", ".")
            if cleaned.lower() in EMPTY_PRICE_TOKENS or self.is_sheet_formula_error(
                value
            ):
                return 0
            try:
                num = float(cleaned)
                if math.isnan(num):
                    return 0
                return int(round(num))
            except ValueError:
                raise ValueError(f"Невозможно преобразовать '{value}' в число")

        raise TypeError(f"Неподдерживаемый тип: {type(value)}")
