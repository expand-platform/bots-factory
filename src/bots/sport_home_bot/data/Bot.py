from dataclasses import dataclass

@dataclass
class ParseMode:
    markdown: str = "markdown"
    markdownV2: str = "markdownV2"
    HTML: str = "HTML"