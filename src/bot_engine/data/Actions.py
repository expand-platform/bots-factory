from dataclasses import dataclass, asdict
from typing import Optional
from bot_engine.data.Users import USER_ACTIONS
from datetime import datetime


@dataclass
class UserAction:
    user_id: int = 0
    chat_id: int = 0
    first_name: str = ""
    username: str = ""
    
    interaction_type: str = USER_ACTIONS.SLASH_COMMAND
    value: Optional[str] = ""
    
    time: datetime = datetime.now()
    
    def to_dict(self):
        dict = asdict(self)
        return dict
    