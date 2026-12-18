from dataclasses import dataclass

@dataclass
class BotList:
    TRADING_BOT: str = "trading-bot"
    SPORT_HOME_BOT: str = "sport-home-bot"
    PLATFORM_BOT: str = "platform-bot"
    REFERRAL_BOT: str = "referral-bot"
    REVIEWS_BOT: str = "reviews-bot"
    SCHOOL_BOT: str = "school-bot"
    FREELANCE_BOT: str = "freelance-bot"

BOT_LIST = BotList() 