from dataclasses import dataclass

NOTION_DOMAIN = "https://expand-platform.notion.site/"
WEBSITE_DOMAIN = "https://expandplatform.com/"
USERNAME = "@"
TELEGRAM_DOMAIN = "https://t.me/"
YOUTUBE_DOMAIN = "https://www.youtube.com/"

@dataclass
class NotionPages:
    """ index """
    home: str = NOTION_DOMAIN
    about: str = f"{NOTION_DOMAIN}about-platform"
    prices: str = f"{NOTION_DOMAIN}prices"
    
    """ coding languages """
    html_css: str = f"{NOTION_DOMAIN}html-css"
    javascript: str = f"{NOTION_DOMAIN}javascript"
    python: str = f"{NOTION_DOMAIN}python"
    php: str = f"{NOTION_DOMAIN}php"
    vue: str = f"{NOTION_DOMAIN}vue"
    node_js: str = f"{NOTION_DOMAIN}node-js"
    full_stack: str = f"{NOTION_DOMAIN}full-stack"
    
    """ tasks & projects """
    tasks: str = f"{NOTION_DOMAIN}tasks"
    projects: str = f"{NOTION_DOMAIN}project"
    

@dataclass
class TelegramLinks:
    """ me """
    best_prepod: str = f"{USERNAME}best\\_prepod"
    damir_teacher: str = f"{USERNAME}damir\\_teacher"

@dataclass
class YouTubeLinks:
    """ me """
    channel: str = f"{YOUTUBE_DOMAIN}@expand_platform"
    


TELEGRAM_LINKS = TelegramLinks()
YOUTUBE_LINKS = YouTubeLinks()
NOTION_PAGES = NotionPages()


