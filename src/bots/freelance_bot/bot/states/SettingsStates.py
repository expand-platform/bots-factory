from telebot.states import State, StatesGroup


class SettingsStates(StatesGroup):
    poll_interval = State()
    work_hours = State()
    max_bid_count = State()
