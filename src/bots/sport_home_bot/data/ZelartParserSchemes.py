from typing import Optional, TypedDict
from dataclasses import dataclass

from bson import ObjectId

class ZelartProductDB(TypedDict):
    _id: ObjectId
    id: int
    title: str
    priceCur: int
    priceWithDiscount: int
    priceBigOpt: float
    bigOptQuantity: int
    priceSrp: int
    isHidden: bool
    url: str
    
class ZelartWebsiteProduct(TypedDict):
    id: int
    title: str
    priceCur: float
    priceWithDiscount: float
    priceSrp: float
    isHidden: bool
    url: str


@dataclass
class ZelartProductDBScheme:
    _id: str = "_id"
    id: str = "id"
    title: str = "title"
    priceCur: str = "priceCur"
    priceWithDiscount: str = "priceWithDiscount"
    priceBigOpt: str = "priceBigOpt"
    bigOptQuantity: str = "bigOptQuantity"
    priceSrp: str = "priceSrp"
    isHidden: str = "isHidden"
    url: str = "url"
    
@dataclass
class ZelartWebsiteProductScheme:
    id: str = "id" 
    title: str = "title" 
    priceCur: str = "priceCur" 
    priceWithDiscount: str = "priceWithDiscount" 
    priceSrp: str = "priceSrp" 
    isHidden: str = "isHidden" 
    url: str = "url" 