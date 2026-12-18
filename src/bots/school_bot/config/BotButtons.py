from dataclasses import dataclass

@dataclass
class BotButtons:
    languages: str = "languages"
    days_of_the_week: str = "days_of_the_week"
    confirm: str = "confirm"
    plan_actions: str = "plan_actions"
    
    

@dataclass
class CallbackProperties:
    language: str = "language"

BOT_BUTTONS = BotButtons()