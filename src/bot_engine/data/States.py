from telebot.handler_backends import State, StatesGroup
from dataclasses import dataclass


class BotStates(StatesGroup):
    #? /us
    us_save_day_id = State()
    us_schedule_saved = State()
    
    #? /cs
    cs_save_day_id = State()

    #? /uu
    uu_select_user = State()
    uu_select_property = State()
    uu_type_new_value = State()

    #? /payment (admin)
    see_payment_status = State()

    #? /ru (admin)
    ru_select_user = State()
    ru_confirm = State()

    #? /plan (admin)
    plan_edit_input = State()

    #? /nv (admin)
    nv_version_number = State()
    nv_changelog = State()
