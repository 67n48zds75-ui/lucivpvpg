from aiogram.dispatcher.filters.state import StatesGroup, State

class search_ref(StatesGroup):
    start = State()

class ControlUser(StatesGroup):
    start = State()

class SendMessage(StatesGroup):
    start = State()

class ChangeMax(StatesGroup):
    start = State()

class ChangeSumma(StatesGroup):
    start = State()

class ChangeRange(StatesGroup):
    start = State()

class ChangeScum(StatesGroup):
    start = State()

class ChangeInvoice(StatesGroup):
    start = State()

class SendAdmin(StatesGroup):
    start = State()

class ChangeBanner(StatesGroup):
    start = State()

class Deposit(StatesGroup):
    start = State()

class Broadcast(StatesGroup):
    start = State()

class Withdraw(StatesGroup):
    start = State()

class Upload(StatesGroup):
    start = State()

class Contest(StatesGroup):
    start = State()

class Bet(StatesGroup):
    start = State()

class GiveMoneyInCasino(StatesGroup):
    start = State()

class GiveBalance(StatesGroup):
    start = State()


class NoGiveBalance(StatesGroup):
    start = State()