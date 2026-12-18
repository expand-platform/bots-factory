from dataclasses import dataclass

@dataclass
class ParseMode:
    MARKDOWN: str = "Markdown"
    MARKDOWNV2: str = "MarkdownV2"
    HTML: str = "HTML"

