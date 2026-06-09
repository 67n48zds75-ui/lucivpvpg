from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from config import BETS_LINK, ADMINS, OWNER_LINK, NEWS_LINK, RULES_LINK, VIPLATS_LINK
import sqlite3
from main import COEFFICIENTS

conn = sqlite3.connect("db.db")
cursor = conn.cursor()


def menu(userid):
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = KeyboardButton("🎰 Играть")
    btn2 = KeyboardButton("🫂 Реферальная Программа")
    btn3 = KeyboardButton("🥷 Профиль")
    btn4 = KeyboardButton("💭 Информация")
    btn5 = KeyboardButton("🚀 Админ-Панель")
    kb.add(btn1)
    kb.add(btn3, btn2)
    kb.add(btn4)
    if userid in ADMINS:
        kb.add(btn5)
    return kb

def info():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🎲 Играть", url=BETS_LINK), InlineKeyboardButton("📄 Новости", url=NEWS_LINK))
    kb.add(InlineKeyboardButton("👤 Поддержка", url=VIPLATS_LINK), InlineKeyboardButton("❓ Правила", url=RULES_LINK))
    return kb

def back_call(call):
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("◀️ Назад", callback_data=call))
    return kb

def ref(userid):
    kb = InlineKeyboardMarkup(row_width=3)
    status = cursor.execute("SELECT akuz FROM users WHERE us_id=?", (userid,)).fetchone()[0]
    kb.add(InlineKeyboardButton("👤 Поддержка", url=OWNER_LINK), InlineKeyboardButton("💰 Вывести", callback_data='send_admin:ref')) 
    if status == 1:
        kb.add(InlineKeyboardButton(f"💸 10% от проиграша реферала", callback_data=f'akuz:0')) 
    else:
        kb.add(InlineKeyboardButton(f"🫂 15$ за 100 рефоф", callback_data=f'akuz:1'))
    return kb

def profile():
    kb = InlineKeyboardMarkup(row_width=3)
    kb.add(InlineKeyboardButton("💳 Пополнить", callback_data='choice_money'), InlineKeyboardButton("💰 Вывод", url='https://t.me/CasaDeWin_Bot?start=withdraw'))
    #kb.add(InlineKeyboardButton("💵 Кэшбек", callback_data='cashback'))
    return kb



def money_select():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🚀 СryptoBot", callback_data='sudomoney'), InlineKeyboardButton("💳 Карта", callback_data='adminss'))
    kb.add(InlineKeyboardButton(" ◀️ Назад", callback_data='profile'))
    return kb


def cashback():
    kb = InlineKeyboardMarkup(row_width=1)
    kb.add(InlineKeyboardButton("👤 Поддержка", url=OWNER_LINK))
    kb.add(InlineKeyboardButton("💰 Вывести", callback_data='send_admin:cashback'))
    #kb.add(InlineKeyboardButton("◀️ Вернуться", callback_data='ref_panel'))
    return kb


def games():
    kb = InlineKeyboardMarkup(row_width=5)
    kb.add(InlineKeyboardButton("🎲 Кубик", callback_data='game:cube'))
    kb.add(InlineKeyboardButton("🎲 Двойной кубик", callback_data='game:twodice')  )
    kb.add(
        InlineKeyboardButton("🪨✂️📄 КНБ", callback_data='game:gamefucker'),
        InlineKeyboardButton('🔥🍀🌧️ ОКВ', callback_data='game:whatfuck')
    )
    kb.add(InlineKeyboardButton("🪙 Орёл/Решка", callback_data='game:dick'))
    kb.add(
        InlineKeyboardButton("🎯 Дартс", callback_data='game:darts'),
        InlineKeyboardButton("⚽️ Футбол", callback_data='game:futboll'), 
        InlineKeyboardButton("🏀 Баскетбол", callback_data='game:baskboll')   
    )


    return kb


def kb_bet(call):
    if call == "cube":
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"🎲 Чет | x{COEFFICIENTS['чет']}", callback_data='bet:чет'),
            InlineKeyboardButton(f"🎲 Нечет | x{COEFFICIENTS['нечет']}", callback_data='bet:нечет'),
            InlineKeyboardButton(f"🎲 Больше | x{COEFFICIENTS['больше']}", callback_data='bet:больше'),
            InlineKeyboardButton(f"🎲 Меньше | x{COEFFICIENTS['меньше']}", callback_data='bet:меньше'),
            InlineKeyboardButton(f"🎲 Сектор 1 | x{COEFFICIENTS['сектор 1']}", callback_data='bet:сектор 1'),
            InlineKeyboardButton(f"🎲 Сектор 2 | x{COEFFICIENTS['сектор 2']}", callback_data='bet:сектор 2'),
            InlineKeyboardButton(f"🎲 Сектор 3 | x{COEFFICIENTS['сектор 3']}", callback_data='bet:сектор 3')
        )
    
    elif call == "gamefucker":
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"✌️ Ножницы | x{COEFFICIENTS['ножницы']}", callback_data='bet:ножницы'),
            InlineKeyboardButton(f"👊 Камень | x{COEFFICIENTS['камень']}", callback_data='bet:камень'),
            InlineKeyboardButton(f"✋ Бумага | x{COEFFICIENTS['бумага']}", callback_data='bet:бумага')
        )
    
    elif call == "twodice":
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"🎲 П1 | x{COEFFICIENTS['победа 1']}", callback_data='bet:победа 1'),
            InlineKeyboardButton(f"🎲 П2 | x{COEFFICIENTS['победа 2']}", callback_data='bet:победа 2'),
            InlineKeyboardButton(f"🎲 Ничья | x{COEFFICIENTS['ничья']}", callback_data='bet:ничья'),
            InlineKeyboardButton(f"🎲 2 Больше | x{COEFFICIENTS['2 больше']}", callback_data='bet:2 больше'),
            InlineKeyboardButton(f"🎲 2 Меньше | x{COEFFICIENTS['2 меньше']}", callback_data='bet:2 меньше'),
           # InlineKeyboardButton(f"🎲 2 Чет | x{COEFFICIENTS['2 чет']}", callback_data='bet:2 чет'),
          #  InlineKeyboardButton(f"🎲 2 Нечет | x{COEFFICIENTS['2 нечет']}", callback_data='bet:2 нечет'),
            InlineKeyboardButton(f"🎲 ПвП | x{COEFFICIENTS['пвп']}", callback_data='bet:пвп')
        )
    
    elif call == "bolling":
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"🎳 Боулинг пвп | x{COEFFICIENTS['боулинг пвп']}", callback_data="bet:боулинг пвп"),
            InlineKeyboardButton(f"🎳 Боулинг чет | x{COEFFICIENTS['боулинг чет']}", callback_data="bet:боулинг чет"),
            InlineKeyboardButton(f"🎳 Боулинг нечет | x{COEFFICIENTS['боулинг нечет']}", callback_data="bet:боулинг нечет"),
            InlineKeyboardButton(f"🎳 Боулинг меньше | x{COEFFICIENTS['боулинг меньше']}", callback_data="bet:боулинг меньше"),
            InlineKeyboardButton(f"🎳 Боулинг больше | x{COEFFICIENTS['боулинг больше']}", callback_data="bet:боулинг больше"),
            InlineKeyboardButton(f"🎳 Страйк | x{COEFFICIENTS['страйк']}", callback_data="bet:страйк")
        )
    
    elif call == "futboll":
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"⚽️ Футбол гол | x{COEFFICIENTS['фут гол']}", callback_data="bet:фут гол"),
            InlineKeyboardButton(f"⚽️ Футбол мимо | x{COEFFICIENTS['фут мимо']}", callback_data="bet:фут мимо")
        )
    elif call == 'baskboll':
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"🏀 Баскетбол гол | x{COEFFICIENTS['баскет гол']}", callback_data="bet:баскет гол"),
            InlineKeyboardButton(f"🏀 Баскетбол мимо | x{COEFFICIENTS['баскет мимо']}", callback_data="bet:баскет мимо")
        )

    elif call == "darts":
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"🎯 Дартс белое | x{COEFFICIENTS['дартс белое']}", callback_data="bet:дартс белое"),
            InlineKeyboardButton(f"🎯 Дартс красное | x{COEFFICIENTS['дартс красное']}", callback_data="bet:дартс красное"),
            InlineKeyboardButton(f"🎯 Дартс мимо | x{COEFFICIENTS['дартс мимо']}", callback_data="bet:дартс мимо"),
            InlineKeyboardButton(f"🎯 Дартс центр | x{COEFFICIENTS['дартс центр']}", callback_data="bet:дартс центр")
        )
    elif call == "number":
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"🎲 Число 1 | x{COEFFICIENTS['число 1']}", callback_data="bet:число 1"),
            InlineKeyboardButton(f"🎲 Число 2 | x{COEFFICIENTS['число 2']}", callback_data="bet:число 2"),
            InlineKeyboardButton(f"🎲 Число 3 | x{COEFFICIENTS['число 3']}", callback_data="bet:число 3"),
            InlineKeyboardButton(f"🎲 Число 4 | x{COEFFICIENTS['число 4']}", callback_data="bet:число 4"),
            InlineKeyboardButton(f"🎲 Число 5 | x{COEFFICIENTS['число 5']}", callback_data="bet:число 5"),
            InlineKeyboardButton(f"🎲 Число 6 | x{COEFFICIENTS['число 6']}", callback_data="bet:число 6")
        )
    elif call == "whatfuck":
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"🔥 Огонь | x{COEFFICIENTS['огонь']}", callback_data='bet:огонь'),
            InlineKeyboardButton(f"🍀 Клевер | x{COEFFICIENTS['клевер']}", callback_data='bet:клевер'),
            InlineKeyboardButton(f"🌧 Вода | x{COEFFICIENTS['вода']}", callback_data='bet:вода')
        )
    elif call == 'dick':
        kb = InlineKeyboardMarkup(row_width=2)
        kb.add(
            InlineKeyboardButton(f"🪙 Орёл | x{COEFFICIENTS['орел']}", callback_data='bet:орел'),
            InlineKeyboardButton(f"🪙 Решка | x{COEFFICIENTS['решка']}", callback_data='bet:решка')
        )



    kb.add(InlineKeyboardButton("◀️ Назад", callback_data='select_game'))
    return kb






def admin():
    status = cursor.execute("SELECT stop FROM settings").fetchone()[0]

    if status == 1:
        status = '🟢'
        call = '0'
    else:
        status = '🔴'
        call = '1'

    status1 = cursor.execute("SELECT ex FROM settings").fetchone()[0]

    if status1 == 1:
        status1 = '🟢'
        call1 = '0'
    else:
        status1 = '🔴'
        call1 = '1'

    status2 = cursor.execute("SELECT fake FROM settings").fetchone()[0]

    if status2 == 1:
        status2 = '🟢'
        call2 = '0'
    else:
        status2 = '🔴'
        call2 = '1'


    kb = InlineKeyboardMarkup(row_width=2)
    btn1 = InlineKeyboardButton("📣 Рассылка", callback_data='broadcast')
    btn2 = InlineKeyboardButton(f"{status2} Фейк ставки", callback_data=f'set_fake:{call2}')
    btn3 = InlineKeyboardButton("📤 Попол. Казну", callback_data='popol')
    btn4 = InlineKeyboardButton("📥 Вывод казны", callback_data='withdraw')
    btn5 = InlineKeyboardButton("🔗 Изм. Счёт", callback_data='change_invoice')
    btn6 = InlineKeyboardButton("🗑️ Удалить Чеки", callback_data='checks')
    btn8 = InlineKeyboardButton("✏️ Изм. Сумму. Вывода", callback_data='change_summa')
    btn9 = InlineKeyboardButton("🗃️ Скачать БД", callback_data='download_db')
    btn16 = InlineKeyboardButton('🗃 Загрузить БД', callback_data='upload')
    btn10 = InlineKeyboardButton("🎉 Упр. Конкурсами", callback_data='control_contest')
    btn11 = InlineKeyboardButton(f"🔍 Поиск пользователя", callback_data=f'control_user')
    btn12 = InlineKeyboardButton("🎰 Изм. Макс. Ставку", callback_data='change_max')
    btn13 = InlineKeyboardButton(f"{status} Стоп ставки", callback_data=f'set_stop:{call}')
    btn14 = InlineKeyboardButton(f"🎛 Упр. Подкруткой", callback_data='control_podkrut')
    btn15 = InlineKeyboardButton(f"◀️ Закрыть", callback_data='closed')
    kb.add(btn1, btn2)
    kb.add(btn3, btn4)
    kb.add(btn5, btn6)
    kb.add(btn14, btn10)
    kb.add(btn9, btn16)
    kb.add(btn11, btn12)
    kb.add(btn13, btn8)
    kb.add(btn15)
    return kb


def podkrut():
    status1 = cursor.execute("SELECT podkrut FROM settings").fetchone()[0]

    if status1 == 1:
        status1 = '🟢'
        call1 = '0'
    else:
        status1 = '🔴'
        call1 = '1'
    status2 = cursor.execute("SELECT fake1 FROM settings").fetchone()[0]

    if status2 == 1:
        status2 = '🟢'
        call2 = '0'
    else:
        status2 = '🔴'
        call2 = '1'

    kb = InlineKeyboardMarkup(row_width=2)
    btn1 = InlineKeyboardButton("💰 Изменить Скам-Сумму", callback_data=f'change_scum')
    btn2 = InlineKeyboardButton("📊 Изменить Диапозон", callback_data=f'change_range')
    btn3 = InlineKeyboardButton(f"⚙️ Подкрутка: {status1}", callback_data=f'set_podkrut:{call1}')
    btn5 = InlineKeyboardButton(f"КНБ/ОВК: {status2}", callback_data=f'set_knd:{call2}')
    btn6 = InlineKeyboardButton("ОВК: 🔴", callback_data='set_fuck:')
    btn7 = InlineKeyboardButton("Монетка: 🔴", callback_data='set_coin:')
    btn4 = InlineKeyboardButton("◀️ Назад", callback_data='admin')
    kb.add(btn1, btn2)
    kb.add(btn3)
    kb.add(btn5, btn6)
    kb.add(btn4)
    return kb


def bet_bot():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("◀️ Назад", callback_data='games'))
    kb.add(InlineKeyboardButton("💳 Пополнить", url='https://t.me/CasaDeWin_Bot?start=dep'))
    return kb

def control(userid):
    kb = InlineKeyboardMarkup(row_width=2)
    btn1 = InlineKeyboardButton("💬 Отправить сообщение", callback_data=f'send_message:{userid}')
    btn2 = InlineKeyboardButton("🗑 Анулировать реф-баланс", callback_data=f'empty_ref:{userid}')
    btn3 = InlineKeyboardButton("🗑 Анулировать реф 10%", callback_data=f'empty_ref_10:{userid}')
    btn5 = InlineKeyboardButton("Выдать баланс", callback_data=f'give_balance:{userid}')
    btn6 = InlineKeyboardButton("Снять баланс", callback_data=f'nogive_balace:{userid}')
    btn4 = InlineKeyboardButton("◀️ Назад", callback_data='control_user')
    kb.add(btn1, btn2, btn3, btn5, btn6)
    kb.add(btn4)
    return kb



def contects():
    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(InlineKeyboardButton("🎰 Количество ставок", callback_data='total_stavka'))
    kb.add(InlineKeyboardButton("💰 Крупная ставка", callback_data='big_stavka'))
    kb.add(InlineKeyboardButton("◀️ Назад", callback_data='admin'))
    return kb

def ts():
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("Поддержка", url=OWNER_LINK))
    return kb