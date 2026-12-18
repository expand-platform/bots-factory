from dataclasses import dataclass
from typing import Optional, TypedDict

class CSVDict(TypedDict):
    _id: str 
    product_code: str 
    title: str 
    price: int 
    is_available: bool 

class DatabaseDict(TypedDict):
    _id: str 
    product_code: str 
    title: str 
    price: int 
    is_available: bool 
    row: int 

@dataclass
class CSVProductScheme:
    _id: str = "_id"
    title: str = "title"
    price: str = "price"
    product_code: str = "product_code"
    is_available: str = "is_available"
    row: str = "row"

@dataclass
class GoogleSheetScheme:
    _id: str = "код"
    product_code: str = "код"
    title: str = "назва"
    price: str = "UAH"
    is_available: str = "наявність"

@dataclass
class CSVProduct:
    _id: str 
    product_code: str 
    title: str 
    price: int 
    is_available: bool
    row: int 

@dataclass
class ChangedCSVProduct:
    _id: str 
    product_code: str

    title: str 
    price: int 
    is_available: bool 
    row: int

    new_title: Optional[str] = None 
    new_price: Optional[int] = None 
    new_is_available: Optional[bool] = None 
    new_row: Optional[int] = None 
    

@dataclass
class ChangedCSVProductScheme:
    _id: str = "_id"
    product_code: str = "product_code"

    title: str = "title" 
    price: str = "price" 
    is_available: str = "is_available" 
    row: str = "row"

    new_title: str = "new_title" 
    new_price: str = "new_price" 
    new_is_available: str = "new_is_available" 
    new_row: str = "new_row"

@dataclass
class ChangedCSVProductData:
    title: Optional[str] = None 
    price: Optional[int] = None 
    is_available: Optional[bool] = None 
    
@dataclass
class DBUpdateResult:
    upserted: int 
    modified: int 
    deleted: int 
    
@dataclass
class ProductsChangeType:
    added: str = "added"
    removed: str = "removed"
    changed: str = "changed"
    