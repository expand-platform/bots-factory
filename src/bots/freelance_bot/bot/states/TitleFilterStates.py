from telebot.states import State, StatesGroup


class TitleFilterStates(StatesGroup):
    title_add = State()
    title_delete = State()
