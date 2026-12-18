from dataclasses import dataclass


@dataclass
class BotCommands:
    start: str = "start"
    conditions: str = "conditions"
    levels: str = "levels"
    facts: str = "facts"
    strategy: str = "strategy"
    info: str = "info"
    faq: str = "faq"
    
    #? admin
    stats: str = "stats"

    
BOT_COMMANDS = BotCommands()
