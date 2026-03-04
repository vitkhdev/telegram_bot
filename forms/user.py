from aiogram.fsm.state import State, StatesGroup


class Form(StatesGroup):
    full_name = State()
    tel = State()
    description = State()

class CloseOrder(StatesGroup):
    description = State()


class FormNotes(StatesGroup):
    notes = State()