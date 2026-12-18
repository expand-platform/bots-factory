from telebot.states import State, StatesGroup


class CategoryStates(StatesGroup):
    category_add = State()
    category_delete = State()
