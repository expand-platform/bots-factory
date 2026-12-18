from dataclasses import dataclass

NOTION_DOMAIN = "https://expand-platform.notion.site/"
TG_USERNAME = "@"
TG_DOMAIN = "https://t.me/"
LANDING_URL = "https://start.expandplatform.com/"
YOUTUBE_CHANNEL = "https://www.youtube.com/@expand_platform"
INSTAGRAM_DOMAIN = "https://www.instagram.com"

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
    """ usernames (direct links) """
    best_prepod_direct: str = f"{TG_USERNAME}best\\_prepod"
    damir_teacher: str = f"{TG_USERNAME}damir\\_teacher"
    platform_bot_direct: str = f"{TG_USERNAME}expand\\_platform\\_bot"
    faq: str = f"{TG_USERNAME}expand\\_partners\\_faq"
    
    """ full (external) links """
    damir_teacher_external: str = f"{TG_DOMAIN}damir\\_teacher"
    platform_bot_external: str = f"{TG_DOMAIN}expand_platform_bot"

@dataclass
class InstagramLinks:
    """ full (external) links """
    expand_code: str = f"{INSTAGRAM_DOMAIN}/expand.code"
    

NOTION_PAGE = NotionPages()
TELEGRAM_LINKS = TelegramLinks()
INSTAGRAM_LINKS = InstagramLinks()


