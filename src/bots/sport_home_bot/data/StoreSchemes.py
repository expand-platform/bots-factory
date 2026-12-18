from dataclasses import dataclass


@dataclass
class WebsiteProduct:
    title: str
    price: float
    is_available: bool
    url: str


@dataclass
class WebsiteProductScheme:
    title: str = "title"
    price: str = "price"
    is_available: str = "is_available"
    url: str = "url"
