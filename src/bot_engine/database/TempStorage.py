from dataclasses import dataclass, field
from typing import Any, Optional

from bot_engine.data.Database import DB_ACTIONS
from bot_engine.data.Users import USER_ACTIONS


@dataclass
class TempStorageVariables:
    day_id: str = "day_id"
    new_schedule_text: str = "new_schedule_text"
    
    #? users
    user_id: str = "user_id"
    real_name: str = "real_name"
    user_property_name: str = "user_property_name"
    user_property_value: str = "user_property_value"
    confirm_choice: str = "confirm_choice"
    plan_text: str = "plan_text"
    version_number: str = "version_number"
    version_changelog: str = "version_changelog"


STORAGE_VARIABLES = TempStorageVariables()


@dataclass
class TempStorage:
    _dict: dict = field(init=False)
    
    def __post_init__(self):
        self._dict = {}

    def show_storage(self) -> None:
        print(self._dict)

    def save_to_dict(self, user_id: int, key: str, value: Any) -> None:
        if user_id not in self._dict: 
            self._dict[user_id] = {}
        self._dict[user_id][key] = value

    def smart_save(
        self,
        user_id: int,
        db_action: str,
        
        button_id: Optional[int] = None,
        button_value: Optional[int] = None,
        input_text: Optional[str] = None,
        
        handler_type: str = USER_ACTIONS.INLINE_KEYBOARD,
    ) -> None:
        
        print("🐍 button_id",button_id)
        print("🐍 button_value",button_value)
        print("🐍 input_text",input_text)
        
        """advanced saving based on db_action and handler type"""
        if handler_type == USER_ACTIONS.INLINE_KEYBOARD:
            #? /us
            if db_action == DB_ACTIONS.update_schedule:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.day_id, value=button_id
                )
                
            #? /cs
            if db_action == DB_ACTIONS.clean_schedule:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.day_id, value=button_id
                )
            
                
            #? /uu
            if db_action == DB_ACTIONS.update_user and button_id:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.user_id, value=button_id
                )
            if db_action == DB_ACTIONS.update_user and button_value:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.user_property_name, value=button_value
                )
                
            #? /payment (admin)
            if db_action == DB_ACTIONS.update_payment_status:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.user_id, value=button_id
                )

            #? /ru (admin)
            if db_action == DB_ACTIONS.select_remove_user:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.user_id, value=button_id
                )
            if db_action == DB_ACTIONS.remove_user and button_value:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.confirm_choice, value=button_value
                )

        if handler_type == USER_ACTIONS.TEXT_INPUT:
            if db_action == DB_ACTIONS.update_schedule:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.new_schedule_text, value=input_text
                )
            if db_action == DB_ACTIONS.update_user:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.user_property_value, value=input_text
                )
            if db_action == DB_ACTIONS.update_plan:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.plan_text, value=input_text
                )
            if db_action == DB_ACTIONS.save_version_number:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.version_number, value=input_text
                )
            if db_action == DB_ACTIONS.update_version:
                self.save_to_dict(
                    user_id=user_id, key=STORAGE_VARIABLES.version_changelog, value=input_text
                )
        self.show_storage()

    def get_user_data(self, user_id: int) -> dict[str, Any]:
        """return stored data for a given user"""
        self.show_storage()
        return self._dict.get(user_id, {})

    def get_value(self, user_id: int, key: Any) -> Any:
        self.show_storage()
        
        # user_dict = self._dict.get(user_id, {})
        # print("🐍 user_dict",user_dict)
        
        # key_value = user_dict.get(key)
        # print("🐍 key_value",key_value)
        
        
        return self._dict.get(user_id, {}).get(key)

    def clean_storage(self) -> None:
        self._dict.clear()
        print("♻ storage cleaned")
        self.show_storage()

TEMP_STORAGE = TempStorage()