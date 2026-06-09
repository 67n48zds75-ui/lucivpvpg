import re
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, InputMediaPhoto
from aiogram import types, Dispatcher, Bot, executor
import requests
import string
import random
from aiogram.dispatcher import FSMContext
from aiogram.contrib.fsm_storage.memory import MemoryStorage
import logging
from datetime import datetime,timedelta
import asyncio
import os
from kb import *
import time
import config
import sqlite3
import states
from pythonping import ping
import pytz
from pyrogram import Client
from pyrogram.types import Message
from collections import deque
from aiogram.utils import executor


bot = Bot(token=config.TOKEN, parse_mode="HTML")
dp = Dispatcher(bot, storage=MemoryStorage())

game_queue = deque()
processing_game = False


#logging.basicConfig(level=logging.INFO)



def random_quote():
    quotes = ['Не переставай верить в свои силы, ведь фортуна уже готова улыбнуться тебе.',
              'Судьба улыбается тем, кто сам создает свою удачу, так что не отступай и верь в себя.',
              'Фортуна не любит тех, кто сдается. Подними голову, ведь скоро она улыбнется тебе.',
              'Фортуна улыбается только тем, кто к этому готов',
              'Фортуна ждет, чтобы ты не утратил надежду, ведь именно тогда она неизбежно улыбнется тебе.',
              'Не переставай верить в свои силы, ведь фортуна уже готова улыбнуться тебе.']

    return random.choice(quotes)


PODKRUT_LOG = []

COEFFICIENTS = {
    'победа 1': 1.9,
    'победа 2': 1.9,
    'п1': 1.9,
    'п2': 1.9,
    'ничья': 2.5,
    'нечет': 1.85,
    'фут гол': 1.3,
    'фут мимо': 1.85,
    'баскет гол': 1.85,
    'баскет мимо': 1.4,
    'больше': 1.85,
    'меньше': 1.85,
    'чет': 1.85,
    'дартс белое': 1.8,
    'дартс красное': 1.8,
    'дартс мимо': 1.8,
    'дартс центр': 1.8,
    'камень': 2.5,
    'ножницы': 2.5,
    'бумага': 2.5,
    'сектор 1': 2.3,
    'сектор 2': 2.3,
    'сектор 3': 2.3,
    'плинко': 1.85,
    'пвп': 1.85,
    '2б': 3,
    '2м': 3,
    '2 больше': 3,
    '2 меньше': 3,
    'огонь': 2.5,
    'клевер': 2.5,
    'вода': 2.5,
    'решка':  1.9,
    'орел': 1.9
}

DICE_CONFIG = {
    'нечет': ("🎲", [1, 3, 5]),
    'фут гол': ("⚽️", [3, 4, 5]),
    'фут мимо': ("⚽️", [1, 2, 6]),
    'баскет гол': ("🏀", [4, 5, 6]),
    'баскет мимо': ("🏀", [1, 2, 3]),
    'больше': ("🎲", [4, 5, 6]),
    'меньше': ("🎲", [1, 2, 3]),
    'чет': ("🎲", [2, 4, 6]),
    'дартс белое': ("🎯", [3, 5]),
    'дартс красное': ("🎯", [2, 4]),
    'дартс мимо': ("🎯", [1]),
    'дартс центр': ("🎯", [6]),
    'сектор 1': ("🎲", [1, 2]),
    'сектор 2': ("🎲", [3, 4]),
    'сектор 3': ("🎲", [5, 6]),
    'плинко': ("🎲", [4, 5, 6]),
    'бумага': ("✋", ['👊']),
    'камень': ("👊", ['✌️']),
    'ножницы': ("✌️", ['✋']),
    'победа 1': ("🎲", [1]),
    'победа 2': ("🎲", [1]),
    'п1': ("🎲", [1]),
    'п2': ("🎲", [1]),
    'ничья': ("🎲", [1]),
    'пвп': ("🎲", [1]),
    '2б': ("🎲", [1]),
    '2м': ("🎲", [1]),
    '2 больше': ("🎲", [1]),
    '2 меньше': ("🎲", [1]),
    'огонь': ("🔥", ["🍀"]),
    'клевер': ("🍀", ["🌧"]),
    "вода": ("🌧", ["🔥"]),
    'орел': ("🪙", ["orel.tgs"]),
    'решка': ("🪙", ['reuka.tgs'])

}

# Функции


def control_money(userid):
    kb = InlineKeyboardMarkup(row_width=2)
    btn1 = InlineKeyboardButton("✅ Одобрить", callback_data=f'money_yes:{userid}')
    btn2 = InlineKeyboardButton("❌ Отклонить", callback_data=f'money_no:{userid}')
    kb.add(btn1, btn2)
    return kb

# Калькуляция винрейта
def calculate_winrate(winning_bets, total_bets):
    if total_bets == 0:
        return 100
    winrate = (winning_bets / total_bets) * 100
    return winrate

def calculate_winrate_by_admin(winning_bets, total_bets):
    if total_bets == 0:
        return 0
    winrate = (winning_bets / total_bets) * 100
    return winrate

def calculate_profite(total_wins_summ, total_loses_summ) -> float:
    if total_loses_summ == 0:
        return 0
    profit = total_wins_summ / total_loses_summ
    return profit
    

def get_all_contests():
    with sqlite3.connect('db.db') as conn:
        cursor = conn.cursor()
        contests = cursor.execute("SELECT * FROM contests WHERE end=0").fetchall()
    return contests

def update_contest(username, contest_id, top1=False, top1_summa=0, top2=False, top2_summa=0, top3=False, top3_summa=0):
    with sqlite3.connect('db.db') as conn:
        cursor = conn.cursor()
        if top1:
            cursor.execute("UPDATE contests SET top1=?, top1_summa=? WHERE id=?", (username,top1_summa,contest_id,))
        if top2:
            conn.execute("UPDATE contests SET top2=?, top2_summa=? WHERE id=?", (username,top2_summa,contest_id,))
        if top3:
            cursor.execute("UPDATE contests SET top3=?, top3_summa=? WHERE id=?", (username,top3_summa,contest_id,))
        conn.commit()

def set_end(contest_id):
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE contests SET end=1 WHERE id=?", (contest_id,))
        conn.commit()

def create_contest(amount, msg_id):
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        
        moscow_tz = pytz.timezone('Europe/Moscow')
        today = moscow_tz.localize(datetime.now())

        
        my_time = timedelta(hours=0, minutes=0)
        new_datetime = datetime.combine(today, datetime.min.time()) + my_time
        

        cursor.execute("INSERT INTO contests(summa,end_date,msg_id,top1_summa,top2_summa,top3_summa) VALUES(?,?,?,0,0,0)", (amount,new_datetime,msg_id,))

def get_contest(contest_id):
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        contest = cursor.execute("SELECT * FROM contests WHERE id=?", (contest_id,)).fetchone()
    return contest


# Функции криптопей

# Генерация рандомного кода для перевода
def generate_random_code(length):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

# Создание счета для пополнения баланса или же казны
def create_invoice(amount):
    headers = {'Crypto-Pay-API-Token': config.CRYPTOPAY_TOKEN}
    data = {'asset': "USDT",'amount': amount}
    r = requests.get("https://pay.crypt.bot/api/createInvoice", data=data, headers=headers).json()
    return {
        'url': r['result']['bot_invoice_url'],
        'invoice_id': r['result']['invoice_id'],
        'invoice_hash': r['result']['hash']
    }


# Получение баланса или же казны
def get_cb_balance():
    headers = {"Crypto-Pay-API-Token": config.CRYPTOPAY_TOKEN}
    r = requests.get("https://pay.crypt.bot/api/getBalance", headers=headers).json()
    for currency_data in r['result']:
        if currency_data['currency_code'] == 'USDT':
            usdt_balance = currency_data['available']
            break
    return usdt_balance

# Трансфер или же по простому перевод
async def transfer(amount, us_id):
    bal = get_cb_balance()
    bal = float(bal)
    amount = float(amount)
    keyb = InlineKeyboardMarkup(row_width=1).add(InlineKeyboardButton("Закрыть", callback_data='close'))
    keyb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("💼 Перейти к пользователю", url=f"tg://user?id={us_id}"))
    if bal < amount:
        try:
            await bot.send_message(us_id, f"<b>[🔔] Вам пришло системное уведомление:</b>\n\n<b><blockquote>Ваша выплата ⌊ {amount}$ ⌉ будет зачислена вручную администратором!</blockquote></b>", reply_markup=keyb)
        except:
            pass
        await bot.send_message(config.LOGS_ID, f"<b>[🔔] Мало суммы в казне для выплаты!</b>\n\n<b><blockquote>Пользователь: {us_id}\nСумма: {amount}$</blockquote></b>", reply_markup=keyb)
        return
    try:
        spend_id = generate_random_code(length=10)
        headers = {"Crypto-Pay-API-Token": config.CRYPTOPAY_TOKEN}
        data = {"asset": "USDT", "amount": float(amount), "user_id": us_id, "spend_id": spend_id}
        requests.get("https://https://pay.crypt.bot/api/transfer", data=data, headers=headers)
        await bot.send_message(config.LOGS_ID, f"<b>[🧾] Перевод!</b>\n\n<b>[💠] Сумма: {amount} USDT</b>\n<b>[🚀] Пользователю: {us_id}</b>", reply_markup=keyb)
    except Exception as e:
        print(e)
        return e

# Создание чека
async def create_check(amount, userid):
    bal = get_cb_balance()
    bal = float(bal)
    amount = float(amount)
    keyb = InlineKeyboardMarkup(row_width=1).add(InlineKeyboardButton("Закрыть", callback_data='close'))
    keyb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("💼 Перейти к пользователю", url=f"tg://user?id={userid}"))
    if bal < amount:
        try:
            await bot.send_message(userid, f"<b>[🔔] Вам пришло системное уведомление:</b>\n\n<b><blockquote>Ваша выплата ⌊ {amount}$ ⌉ будет зачислена вручную администратором!</blockquote></b>", reply_markup=keyb)
        except:
            pass
        await bot.send_message(config.LOGS_ID, f"<b>[🔔] Мало суммы в казне для выплаты!</b>\n\n<b><blockquote>Пользователь: {userid}\nСумма: {amount}$</blockquote></b>", reply_markup=keyb)
        return
    headers = {"Crypto-Pay-API-Token": config.CRYPTOPAY_TOKEN}
    data = {"asset": "USDT", "amount": float(amount), "pin_to_user_id": userid}
    r = requests.get("https://pay.crypt.bot/api/createCheck", headers=headers, data=data).json()
    await bot.send_message(config.LOGS_ID, f"<b>[🧾] Создан чек!</b>\n\n<b>[💠] Сумма: {amount} USDT</b>\n<b>[🚀] Прикрепен за юзером: {userid}</b>", reply_markup=keyb)
    return r["result"]["bot_check_url"]

# Конвертация USD -> RUB
async def convert(amount_usd):
    headers = {"Crypto-Pay-API-Token": config.CRYPTOPAY_TOKEN}
    r = requests.get("https://pay.crypt.bot/api/getExchangeRates", headers=headers).json()
    for data in r['result']:
        if data['source'] == 'USDT' and data['target'] == 'RUB':
            rate = data['rate']
            amount_rub = float(amount_usd) * float(rate)
    return amount_rub

def check_status(invoice_id):
    headers = {"Crypto-Pay-API-Token": config.CRYPTOPAY_TOKEN}
    data = {"asset": 'USDT', "invoice_ids": invoice_id}
    r = requests.get(f"https://pay.crypt.bot/api/getInvoices", data=data,  headers=headers).json()
    return r['result']['items'][0]['status']


# Проверка подписки
async def is_subscribed_to_channel(user_id, mention):
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        exist = cursor.execute("SELECT * FROM users WHERE us_id=?", (user_id,)).fetchone()
        if not exist:
            cursor.execute("INSERT INTO users(us_id,username) VALUES(?,?)", (user_id,mention,))
            conn.commit()
        user = cursor.execute("SELECT * FROM users WHERE us_id=?", (user_id,)).fetchone()
    try:
        chat_id = config.CHANNEL_ID
        check_member = await bot.get_chat_member(chat_id, user_id)
        if check_member.status not in ["member", "administrator", "creator"]:
            return False
        else:
            return True
    except:
        pass

# Команды бота

# /withdraw
@dp.message_handler(commands=['withdraw'])
async def fucker_withdraw(message: types.Message):
    kb1 = InlineKeyboardMarkup()
    kb1.add(InlineKeyboardButton("💰 Вывод", callback_data='withdraw_balance'))
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
    await message.answer_photo(open("vsdos.png", 'rb') ,f"💰 Вывод:\n\n💵 Баланс: {balance:.2f}$", reply_markup=kb1)

# /game
@dp.message_handler(commands=['games'])
async def fucker_game(message: types.Message):
    await message.answer("<b>🎮 Выберите игру, на которую хотите сделать ставку\n\nПосле оплаты, Ваша ставка сыграет в нашем канале</b>", reply_markup=games())

# /ref
@dp.message_handler(commands=['ref'])
async def fucker_ref(message: types.Message):
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        total_refs = cursor.execute("SELECT COUNT(*) FROM users WHERE ref=?", (message.from_user.id,)).fetchone()[0]
        balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
        ref_balance = cursor.execute("SELECT ref_balance FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
        zarabotok = cursor.execute("SELECT zarabotor FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
        akuz = cursor.execute("SELECT akuz FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
        ref_balance = float(ref_balance)
        ref_balance = f"{ref_balance:.2f}"
    bot_username = await bot.get_me()
   
    ref_link = f"<b>https://t.me/{bot_username.username}?start=ref_{message.chat.id}</b>"

    balance_display = ref_balance if akuz == 1 else balance
    program_rules = ("• Вы получаете <code>15$</code> за <code>100</code> рефералов." if akuz == 1 else "• Вы получаете <code>10%</code> с каждого проигрыша своего реферала.")

    message_text = (
        f"<b>🫂 Реферальная программа</b>\n\n"
        f"<blockquote>"
        f"<b>• Ваша реферальная ссылка:</b>\n{ref_link}\n\n"
        f"<b>• Количество рефералов:</b> <code>{total_refs}</code>\n"
        f"<b>• Баланс:</b> <code>{balance_display}$</code>\n"
        f"<b>• Заработано:</b> <code>{zarabotok:.2f}$</code>"
        f"</blockquote>\n\n"
        f"<b>❓ Как работает реферальная программа:</b>\n"
        f"<blockquote><b>{program_rules}</b></blockquote>"
        )
    await message.answer_photo(open("ref.png", 'rb'), message_text, reply_markup=ref(message.from_user.id))

@dp.message_handler(commands=['profile'])
async def fucker_profile(message: types.Message):
    with sqlite3.connect('db.db') as conn:
        cursor = conn.cursor()
        winning_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (message.from_user.id,)).fetchone()[0] or 0
                

        total_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE us_id=?", (message.chat.id,)).fetchone()[0] or 0
        total_wins = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (message.chat.id,)).fetchone()[0] or 0
        total_lose = cursor.execute("SELECT COUNT(*) FROM bets WHERE lose=1 AND us_id=?", (message.chat.id,)).fetchone()[0] or 0
        total_bets_summ = cursor.execute("SELECT SUM(summa) FROM bets WHERE us_id=?", (message.chat.id,)).fetchone()[0] or 0
        join_date_str = cursor.execute("SELECT join_date FROM users WHERE us_id=?", (message.chat.id,)).fetchone()[0] or 0
        max_win = cursor.execute("SELECT MAX(summa) FROM bets WHERE win=1 AND us_id=?", (message.chat.id,)).fetchone()[0] or 0
        max_bet = cursor.execute("SELECT MAX(summa) FROM deposits WHERE us_id=?", (message.chat.id,)).fetchone()[0] or 0
        winning_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (message.chat.id,)).fetchone()[0] or 0
        balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (message.chat.id,)).fetchone()[0]

        winrate = calculate_winrate(winning_bets, total_bets)
        join_date = datetime.strptime(join_date_str, "%Y-%m-%d %H:%M:%S")
        formatted_date_str = join_date.strftime("%d.%m.%Y")        
        
        await message.answer_photo(open("profile.png", 'rb'), f"""
<b>🥷 Профиль:

<blockquote>🤍 Баланс: <code>{balance:.2f}</code></blockquote>

<blockquote>🪪 Никнейм: {message.chat.first_name}
⚙️ Юзернейм: @{message.chat.username if message.chat.username else 'Нет'}
🆔 ID: {message.chat.id}</blockquote>

<blockquote>🏆 Winrate: <code>{winrate:.2f}%</code>
💸 Вы поставили: <code>{total_bets_summ:.2f}$</code> за <code>{total_bets}</code> игр
🏅 Максимальный выигрыш: <code>{max_win:.1f}$</code>
🎰 Максимальная ставка: <code>{max_bet:.1f}$</code>
📆 Дата регистрации: {formatted_date_str}</blockquote></b>""",reply_markup=profile())


@dp.message_handler(commands=['dep'])
async def fucker_dep(message: types.Message):
    await message.answer_photo(open("profile.png", 'rb'), f"<b>💰 Пополнение баланса — CasaDeWin\n\n<blockquote>⬇️ Выберите способ пополнения:</blockquote></b>", reply_markup=money_select())


@dp.message_handler(commands=['info'])
async def fucker_info(message: types.Message):
    await message.answer_photo(open("about.png", 'rb'),f"<b>💭 Информация о проекте <a href='{config.BETS_LINK}'>{config.CASINO_NAME}</a></b>", reply_markup=info())


# /start
@dp.message_handler(commands=['start'], state='*')
async def poshel_nahuy_telebot(message: types.Message, state: FSMContext):
    global kb
    await state.finish()
    args = message.get_args()
    if args:
        if args.startswith('ref_'):
            referrer = args.split("ref_")[1]
            if message.from_user.id == referrer:
                pass
            else:
                with sqlite3.connect("db.db") as conn:
                    cursor = conn.cursor()
                    exist = cursor.execute("SELECT * FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()
                    akuz = cursor.execute("SELECT akuz FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()
                if exist:
                    pass
                else:
                    if akuz == 1:
                        with sqlite3.connect("db.db") as conn:
                            cursor = conn.cursor()
                            cursor.execute("INSERT INTO users(us_id,username,ref) VALUES(?,?,?)", (message.from_user.id,message.from_user.mention,referrer,))
                            conn.commit()
                            await bot.send_message(referrer, f"<b>У вас новый реферал!\n└ {message.from_user.mention}</b>")
                    else:
                        with sqlite3.connect("db.db") as conn:
                            cursor = conn.cursor()
                            cursor.execute("INSERT INTO users(us_id,username) VALUES(?,?)", (message.from_user.id,message.from_user.mention,))
                            cursor.execute("UPDATE users SET akuz_total=akuz_total+? WHERE us_id=?", (1,ref,))
                            conn.commit()
                            await bot.send_message(referrer, f"<b>У вас новый реферал!\n└ {message.from_user.mention}</b>")
                    check = await is_subscribed_to_channel(message.from_user.id, message.from_user.mention)
                    if check:
                        await message.answer(f"👋 <b><a href='tg://user?id={message.chat.id}'>{message.chat.first_name}</a>, добро пожаловать в <a href='{config.BETS_LINK}'>{config.CASINO_NAME}</a></b> 🎲", reply_markup=menu(message.from_user.id), disable_web_page_preview=True)
                    else:
                        keyb = InlineKeyboardMarkup(row_width=1)
                        keyb.add(InlineKeyboardButton("🎲 Подписаться", url=config.BETS_LINK))
                        keyb.add(InlineKeyboardButton("🔍 Проверить подписку", callback_data='check_subs'))
                        await message.answer("<b>⚠️ Перед началом использования бота необходимо подписаться на наш Telegram-канал.</b>", reply_markup=keyb)
        if args == 'withdraw':
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                exist = cursor.execute("SELECT * FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()
                if exist:
                    pass
                else:
                    with sqlite3.connect("db.db") as conn:
                        cursor = conn.cursor()
                        cursor.execute("INSERT INTO users(us_id,username) VALUES(?,?)", (message.from_user.id,message.from_user.mention,))
                        conn.commit()
                with sqlite3.connect("db.db") as conn:
                    cursor = conn.cursor()
                    balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
            
            kb1 = InlineKeyboardMarkup()
            kb1.add(InlineKeyboardButton("💰 Вывод", callback_data='withdraw_balance'))
            await message.answer_photo(open("vsdos.png", 'rb') ,f"💰 Вывод:\n\n💵 Баланс: {balance:.2f}$", reply_markup=kb1)
        if args == 'game':
            await message.answer("<b>🎮 Выберите игру, на которую хотите сделать ставку\n\nПосле оплаты, Ваша ставка сыграет в нашем канале</b>", reply_markup=games())
        if args == 'dep':
            await message.answer_photo(open("profile.png", 'rb'), f"<b>💰 Пополнение баланса — CasaDeWin\n\n<blockquote>⬇️ Выберите способ пополнения:</blockquote></b>", reply_markup=money_select())
    else:
        check = await is_subscribed_to_channel(message.from_user.id, message.from_user.mention)
        if check:
            await message.answer(f"👋 <b><a href='tg://user?id={message.chat.id}'>{message.chat.first_name}</a>, добро пожаловать в <a href='{config.BETS_LINK}'>{config.CASINO_NAME}</a></b> 🎲", reply_markup=menu(message.from_user.id), disable_web_page_preview=True)
        else:
            keyb = InlineKeyboardMarkup(row_width=1)
            keyb.add(InlineKeyboardButton("🎲 Подписаться", url=config.BETS_LINK))
            keyb.add(InlineKeyboardButton("🔍 Проверить подписку", callback_data='check_subs'))
            await message.answer("<b>⚠️ Перед началом использования бота необходимо подписаться на наш Telegram-канал.</b>", reply_markup=keyb)

    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        exist = cursor.execute("SELECT * FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()
        if not exist:
            cursor.execute("INSERT OR IGNORE INTO users(us_id, username) VALUES(?,?)", (message.from_user.id, message.from_user.mention))
        else:
            cursor.execute("UPDATE users SET username=? WHERE us_id=?", (message.from_user.mention, message.from_user.id))
        conn.commit()






# Поиск реферала
@dp.message_handler(state=states.search_ref.start)
async def ref_search(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    await bot.delete_message(message.chat.id, msg_id)
    await state.finish()

    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        user = cursor.execute("SELECT * FROM users WHERE username=?", (message.text,)).fetchone()

    if not user:
        msg = await message.answer(f"<blockquote><b>🔴 {message.text} не существует!</b></blockquote>", reply_markup=back_call("refs"))
    else:
        if user[4] != message.from_user.id:
            msg = await message.answer(f"<blockquote><b>🔴 {message.text} не ваш реферал!</b></blockquote>", reply_markup=back_call("refs"))
        else:
            msg = await message.answer(f"<blockquote><b>🟢 {message.text} ваш реферал!</b></blockquote>", reply_markup=back_call("refs"))
    

    await message.delete()



@dp.message_handler(state=states.Bet.start)
async def BetFromBot(message: types.Message, state: FSMContext):
    data = await state.get_data()
    bet_type = data.get("bet")
    msg_id = data.get("msg")
    bot_username = await bot.get_me()

    await bot.delete_message(message.chat.id, message.message_id)
    # await bot.delete_message(message.chat.id, msg_id)

    try:
        bet_summ = float(message.text)

        with sqlite3.connect('db.db') as conn:
            cursor = conn.cursor()
            balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]

        if balance < bet_summ:
            await message.answer(f"⚠️ Недостаточно средств. Баланс: {balance:.2f}$", reply_markup=back_call("select_game"))
            await state.finish()
            return

        elif bet_summ < 0.2:
            await message.answer("⚠️ Ставка должна быть больше 0.2$", reply_markup=back_call("select_game"))
            return

        else:
            with sqlite3.connect('db.db') as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET balance=balance-? WHERE us_id=?", (bet_summ, message.from_user.id))
                conn.commit()

            name = message.chat.full_name
            user_id = message.chat.id
            emoji, winning_values = DICE_CONFIG[bet_type]
            parsed_data = parse_bot(name, bet_type, bet_summ, user_id)

            keyb = InlineKeyboardMarkup()
            keyb.add(InlineKeyboardButton("🔄 Повторить ставку", callback_data=f'bet:{bet_type}'))
            keyb.add(InlineKeyboardButton("🏛️ Главное меню", callback_data='select_game'))

            await message.answer(f"Ставка создана!\n\nСумма: {bet_summ} USD\n {emoji} Выбор: {bet_type}")
            msg = []

            winning_amount_usd = bet_summ * COEFFICIENTS[bet_type]

            if bet_type in ['орел', 'решка']:  
                coins = ['orel.tgs', 'reuka.tgs']
                choice = random.choice(coins)
                dice_message = await bot.send_sticker(user_id, sticker=open(choice, 'rb'))
                dice_result = choice
                result = dice_result in winning_values
            elif bet_type in ['камень', 'ножницы', 'бумага', 'огонь', 'клевер', 'вода']:
                dice_message = await bot.send_message(user_id, text=emoji)
                dice_result = dice_message.text
                result = None 
            else:
                dice_message = await bot.send_dice(user_id, emoji=emoji)
                dice_result = dice_message.dice.value
                dice_msg = dice_message.message_id
                result = dice_result in winning_values

            bet_msg = await bot.send_message(config.CHANNEL_ID, f"""<b><a href='https://t.me/{bot_username.username}'>[🏛️] Трансляция игры из бота.</a> 

<blockquote>[🤵] Игрок - {message.chat.full_name}</blockquote>
<blockquote>[{emoji}] Ставит на {bet_type}</blockquote>
<blockquote>[💵] Сумма ставки - {bet_summ:.2f} USDT</blockquote></b>""", disable_web_page_preview=True)

            await bot.forward_message(config.CHANNEL_ID, from_chat_id=user_id, message_id=dice_message.message_id)

            result_message, keyboard = await send_result_message1(result, parsed_data, dice_result, COEFFICIENTS[bet_type], user_id, message.message_id)
            image = config.LOSE_IMAGE if '[💔] Проигрыш в доме!' in result_message else config.WIN_IMAGE
            if '[🖤] Ничья в доме!' not in result_message: 
                await bot.send_photo(config.CHANNEL_ID, open(image, 'rb'), result_message, reply_markup=keyboard)

            with sqlite3.connect('db.db') as conn:
                cursor = conn.cursor()
                balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]

            if '[💔] Проигрыш в доме!' in result_message:
                await message.answer(f"[💔] Проигрыш!\n\n[💸] Ваш проигрыш: {bet_summ:.2f}$\n[💰] Ваш баланс: {balance:.2f}", reply_markup=keyb)
            elif "[🖤] Ничья в доме!" in result_message:
                summa = bet_summ * 0.7
                await message.answer(f"[🖤] Ничья!\n\n[💸] Ваш выигрыш: {summa:.2f}$ (сумма с комиссией 30%)\n[💰] Ваш баланс: {balance:.2f}", reply_markup=keyb)
            else:
                await message.answer(f"[🤍] Победа!\n\n[💸] Ваш выигрыш: {winning_amount_usd:.2f}$\n[💰] Ваш баланс: {balance:.2f}", reply_markup=keyb)

            await state.finish()

    except ValueError:
        await message.answer("Отправляйте сумму числами! Повторите попытку еще раз!", reply_markup=None)

    except Exception as e:
        print(e)
        await message.answer("Произошла ошибка. Пожалуйста, попробуйте еще раз.", reply_markup=None)



# Управление пользователем
@dp.message_handler(state=states.ControlUser.start)
async def control_user(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    await bot.delete_message(message.chat.id, msg_id)
    await state.finish()
    if message.text.isdigit():
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            user = cursor.execute("SELECT * FROM users WHERE us_id=?", (message.text,)).fetchone()
        if not user:
            msg = await message.answer("<b️>Пользователь с таким ID не найден.</b>", reply_markup=back_call("control_user"))
        else:
            msg = await message.answer(f"<b>️Пользователь {user[2]}</b>", reply_markup=control(user[0]))
    else:
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            user = cursor.execute("SELECT * FROM users WHERE username=?", (message.text,)).fetchone()
        if not user:
            msg = await message.answer("<b>Пользователь с таким username не найден.</b>", reply_markup=back_call("control_user"))
        else:
            msg = await message.answer(f"<b>💠 Пользователь {user[2]}</b>", reply_markup=control(user[0]))
    

    await message.delete()

# Отправление сообщения пользователю
@dp.message_handler(state=states.SendMessage.start)
async def send_message_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    user_id = data.get('user_id')
    await bot.delete_message(message.chat.id, msg_id)
    await state.finish()
    await bot.send_message(user_id, f"<blockquote><b>💌 Сообщение от администратора: <code>{message.text}</code></b></blockquote>")
    msg = await message.answer("<b>💠 Сообщение отправлено!</b>", reply_markup=back_call(f"control_user:{user_id}"))

    await message.delete()


@dp.message_handler(state=states.Upload.start, content_types=['document'])
async def upload(message: types.Message, state: FSMContext):
    try:
       file = await bot.get_file(message.document.file_id)

       await bot.download_file(file.file_path)

       date_time = datetime.fromisoformat(str(datetime.now()))
       times = str(date_time.strftime( "%d.%m.%Y в %H:%M:%S" ))

       await message.answer(f"<b>🗄 База данных успешно загружена на сервер!\n\n⏱ Дата загрузки - <code>{times}</code></b>", reply_markup=back_call('admin'))
       await state.finish()

    except:
       await state.finish()




# Новая максимальная ставка
@dp.message_handler(state=states.ChangeMax.start)
async def change_max(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    await bot.delete_message(message.chat.id, msg_id)
    await state.finish()
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE settings SET max_amount=?", (message.text,))
        conn.commit()
    msg = await message.answer(f"<b>Максимальная сумма ставки была изменена на <code>{message.text}</code> $</b>", reply_markup=back_call("admin"))

    await message.delete()

@dp.message_handler(state=states.ChangeScum.start)
async def change_scum(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    await bot.delete_message(message.chat.id, msg_id)
    await state.finish()
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE settings SET scum=?", (message.text,))
        conn.commit()
    msg = await message.answer(f"<b>Скам-Сумма была изменена на <code>{message.text}</code> $</b> ", reply_markup=back_call("admin"))

    await message.delete()

@dp.message_handler(state=states.ChangeSumma.start)
async def change_scum(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    await bot.delete_message(message.chat.id, msg_id)
    await state.finish()
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE settings SET summa=?", (message.text,))
        conn.commit()
    await message.answer(f"<b>Мин-Сумма была изменена на <code>{message.text}</code> $</b> ", reply_markup=back_call("admin"))

    await message.delete()

@dp.message_handler(state=states.Contest.start)
async def contest_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    await bot.delete_message(message.chat.id, msg_id)
    await message.delete()
    if message.text.isdigit():
        kb2 = types.InlineKeyboardMarkup()
        kb2.add(types.InlineKeyboardButton(text="🔃 Обновить топ", callback_data='update_contest'))
        kb2.add(types.InlineKeyboardButton(text="⚡ Сделать ставку", url=config.BET_URL))

        msg = await bot.send_message(config.CHANNEL_ID,f"""<b>[🎰] Конкурс от <i>{config.CASINO_NAME}</i> на самое большое кол-во ставок!

💰 Выигрыш: <code>{message.text}$</code>           

💸 Суть конкурса сделать самую крупную ставку до 00:00</b>

<i>Наш топ ⤵️</i>
""",reply_markup=kb2)
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            moscow_tz = datetime.now(pytz.timezone('Europe/Moscow'))

            my_time = timedelta(hours=0, minutes=0)
            new_datetime = datetime.combine(moscow_tz, datetime.min.time()) + my_time

            cursor.execute("INSERT INTO contests(summa,end_date,msg_id,top1_summa,top2_summa,top3_summa) VALUES(?,?,?,0,0,0)", (message.text,new_datetime,msg.message_id,))
            conn.commit()
        await bot.pin_chat_message(config.CHANNEL_ID, msg.message_id)
        
        await message.answer("<b>🎉 Создать конкурс</b>\n\nКонкурс создан!", reply_markup=back_call('admin'))
    else:
        await message.answer("<b>❌ Ошибка:</b> Пожалуйста, введите корректное число.", reply_markup=back_call('admin'))



@dp.message_handler(state=states.ChangeRange.start)
async def change_scum(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    await bot.delete_message(message.chat.id, msg_id)
    await state.finish()
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE settings SET range=?", (message.text,))
        conn.commit()
    msg = await message.answer(f"<b>Диапозон был изменен на <code>{message.text}</code></b> ", reply_markup=back_call("admin"))


    await message.delete()

@dp.message_handler(state=states.SendAdmin.start)
async def send_text(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    userid = data.get('userid')
    send = data.get('send')
    summa = float(message.text)
    text_send = 'Реф.система' if 'ref' in send else 'Кэш-бек'
    
    with sqlite3.connect('db.db') as conn:
        cursor = conn.cursor()
        summ = 15
        balance = float(cursor.execute(f"SELECT {send} FROM users WHERE us_id=?", (userid,)).fetchone()[0])
   
   
    await bot.delete_message(message.chat.id, msg_id)
    await state.finish()
    
    
    cur = datetime.now()
    time = cur.strftime("%d.%m.%Y")
    time_hour = cur.strftime("%H:%M:%S")
    
    
    await bot.delete_message(message.chat.id, message.message_id)
    if balance < summa:
        await message.answer("<b>❌ Сумма превышает ваш баланс!</b>")
    elif summa < summ:
        await message.answer(f"<b>❌ Вводите сумму от <code>{summ}</code>$!</b>")

    else:
        try:
            keyb = types.InlineKeyboardMarkup().add(types.InlineKeyboardButton("💼 Перейти к пользователю", url=f"tg://user?id={userid}"))
            await message.answer(f"<b>🎉 Ваша заявка на вывод <code>{message.text}$</code> успешно создана и отправлена администрации на рассмотрение!</b>", reply_markup=back_call("menu"))
            
            await bot.send_message(config.VIPLATS_ID, f"<b>🔔 Новая заявка на вывод [{text_send}]!\n\n<blockquote>👤 Пользователь: <code>{userid}</code></blockquote>\n<blockquote>💳 Сумма: <code>{float(summa):.2f}$</code></blockquote>\n<blockquote>⏰ Время запроса: <code>{time}</code> в <code>{time_hour}</code></blockquote></b>", reply_markup=control_money(userid))
            await bot.send_message(config.LOGS_ID, f"<b>💸 Новая заявка на вывод\n\n<blockquote>Пользователь: {userid}\nСумма: <code>{float(summa):.2f}</code>$</blockquote></b>", reply_markup=keyb)
            
            with sqlite3.connect('db.db') as conn:
                cursor = conn.cursor()
                cursor.execute("INSERT OR IGNORE INTO queue(us_id, summa, data, text) VALUES(?,?,?,?)", (userid, summa, cur, text_send,))
                conn.commit()

        except Exception as e:
            print(e)
            await message.answer("<b>❌ Вводите сумму цифрами!</b>", reply_markup=back_call('menu'))
    
    


@dp.message_handler(state=states.GiveBalance.start)
async def send_message_handler(message: types.Message, state: FSMContext):
    try:

        data = await state.get_data()
        user_id = data.get('user_id')
        
        try:
            amount = float(message.text)
        except ValueError:
            await message.answer("Пожалуйста, введите числовое значение для баланса.")
            return
            
    
        await state.finish()
        
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET balance = balance + ? WHERE us_id = ?", (amount, user_id))
            conn.commit()
        
    
        await bot.send_message(user_id, f"<b>Ваш выдан баланс от администратора в виде суммы: <code>{amount}$</code></b>")
        await message.answer("<b>Баланс выдан!</b>", reply_markup=back_call(f"control_user:{user_id}"))
        await message.delete()
        
    except Exception as e:
        print(f"Error in send_message_handler: {e}")
        await message.answer("Произошла ошибка при обработке запроса.")

@dp.message_handler(state=states.NoGiveBalance.start)
async def sendmessage_handler(message: types.Message, state: FSMContext):
    try:

        data = await state.get_data()
        user_id = data.get('user_id')
        
        try:
            amount = float(message.text)
        except ValueError:
            await message.answer("Пожалуйста, введите числовое значение для баланса.")
            return
            
    
        await state.finish()
        
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET balance = balance - ? WHERE us_id = ?", (amount, user_id))
            conn.commit()
        
    
        await bot.send_message(user_id, f"<b>Ваш баланс снятв виде суммы: <code>{amount}$</code></b>")
        await message.answer("<b>Баланс выдан!</b>", reply_markup=back_call(f"control_user:{user_id}"))
        await message.delete()
        
    except Exception as e:
        print(f"Error in send_message_handler: {e}")
        await message.answer("Произошла ошибка при обработке запроса.")

# Установка нового счета
@dp.message_handler(state=states.ChangeInvoice.start)
async def change_invoice(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    await bot.delete_message(message.chat.id, msg_id)
    await state.finish()
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE settings SET invoice_link=?", (message.text,))
        conn.commit()
    msg = await message.answer(f"<b>Счет был изменен на <code>{str(message.text)}</code></b>", reply_markup=back_call("admin"))


    await message.delete()

async def check_crypto_status(invoice_id, us_id, summa):
    start_time = time.time()  
    execution_time = 5 * 60  
    status = check_status(invoice_id)
    
    try:  
        while status != 'paid':
            current_time = time.time()
            if current_time - start_time > execution_time:
                return f'ID платежа: {invoice_id}\n\nСрок оплаты истек'
            
            
            await asyncio.sleep(5)  
            status = check_status(invoice_id) 

        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (us_id,))
            cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, us_id,))
            conn.commit()
        
        return f'<b>💸 Баланс был успешно пополнен на {balance}.</b>'
            
    except Exception as e:
        print(f'Ошибка при получении статуса инвойса: {e}')
        return '❌ Произошла ошибка при обработке платежа.'


@dp.message_handler(state=states.GiveMoneyInCasino.start)
async def GiveMoneyInCasino(message: types.Message, state: FSMContext):
    data = await state.get_data()
    summa = float(message.text)
    msg_id = data.get('msg_id')
    try:
        invoice = create_invoice(summa)
        keyb = InlineKeyboardMarkup(row_width=1).add(InlineKeyboardButton("Оплатить", url=invoice['url']))
        msg_text = await message.answer(f"Введите сумму для пополнения:",reply_markup=keyb)
        await state.finish()
        await message.answer(await check_crypto_status(invoice['invoice_id'], message.chat.id, summa))
        await msg_text.edit_reply_markup(reply_markup=None)
    except Exception as e:
        print(e)
        await message.answer("Отправляйте сумму числами! Повторите попытку еще раз!", reply_markup=None)



# Депозит
@dp.message_handler(state=states.Deposit.start)
async def deposit_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    await bot.delete_message(message.chat.id, msg_id)
    await state.finish()
    try:
        summa = float(message.text)
        summa_text = f"{summa:.2f}"
        invoice = create_invoice(summa)
        keyb = InlineKeyboardMarkup(row_width=1).add(InlineKeyboardButton("Оплатить", url=invoice), InlineKeyboardButton("◀️ Назад", callback_data='popol'))
        msg = await message.answer(f"<b>Пополнение казны на сумму {summa_text}$</b>", reply_markup=keyb)
    except:
        msg = await message.answer("<b>💠 Отправляйте сумму числами! Повторите попытку еще раз!</b>", reply_markup=back_call("admin"))
    

    await message.delete()

@dp.message_handler(state=states.Broadcast.start)
async def broadcast_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg1_id = data.get('msg1_id')
    msg2_id = data.get('msg2_id')
    text = data.get('text')
    #await bot.delete_message(message.chat.id, msg1_id)
    #await bot.delete_message(message.chat.id, msg2_id)
    msg = await message.answer("<b>Идёт рассылка...</b>")
    await message.delete()
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        users = cursor.execute("SELECT us_id FROM users").fetchall()
        failed = 0
        success = 0
        for user in users:
            try:
                await bot.send_message(user[0], text)
                success += 1
            except:
                failed += 1
        await msg.edit_text(f"<b>Рассылка завершена!\n\nОтправлено: <code>{success}</code> шт.\nНе отправлено: <code>{failed}</code> шт.</b>", reply_markup=back_call("admin"))




# Колбэки
@dp.callback_query_handler(lambda call: True, state='*')
async def calls(call: types.CallbackQuery, state: FSMContext):
    await state.finish()
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        exist = cursor.execute("SELECT * FROM users WHERE us_id=?", (call.from_user.id,)).fetchone()
        if not exist:
            cursor.execute("INSERT OR IGNORE INTO users(us_id,username) VALUES(?,?)", (call.from_user.id,call.from_user.mention,))
        else:
            cursor.execute("UPDATE users SET username=? WHERE us_id=?", (call.from_user.mention,call.from_user.id,))
        conn.commit()

    
    
    if call.data == 'check_subs':
        check = await is_subscribed_to_channel(call.message.chat.id, call.message.chat.mention)
        if check:
            await call.message.edit_text(f"<b>❤️ Благодарим вас за подписку.\n\n🍀 Удачных игр!</b>", reply_markup=back_call('closed'))         
                
    elif call.data == 'menu':
        with sqlite3.connect('db.db') as conn:
            cursor = conn.cursor()
            winning_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (call.from_user.id,)).fetchone()[0]
                

            total_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE us_id=?", (call.from_user.id,)).fetchone()[0]
            total_wins = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (call.from_user.id,)).fetchone()[0]
            total_lose = cursor.execute("SELECT COUNT(*) FROM bets WHERE lose=1 AND us_id=?", (call.from_user.id,)).fetchone()[0]
        


            winning_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (call.from_user.id,)).fetchone()[0]
            winrate = calculate_winrate(winning_bets, total_bets)
        
        file = InputMediaPhoto(open(config.PROFILE_IMAGE, 'rb'), f"<b>⚡️ Ваш профиль:<blockquote>• Winrate: <code>{winrate:.2f}%</code>\n\n• Количество выигрышей: <code>{total_wins} шт.</code>\n• Количество проигрышей: <code>{total_lose} шт.</code>\n\n• Всего ставок: <code>{total_lose} шт.</code></blockquote></b>")
        
        await call.message.edit_media(file, reply_markup=menu(call.message.chat.id))
    elif call.data == 'profile':
       # await call.message.delete()
        with sqlite3.connect('db.db') as conn:
            cursor = conn.cursor()
            winning_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (call.message.from_user.id,)).fetchone()[0] or 0
                

            total_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE us_id=?", (call.message.chat.id,)).fetchone()[0] or 0
            total_wins = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (call.message.chat.id,)).fetchone()[0] or 0
            total_lose = cursor.execute("SELECT COUNT(*) FROM bets WHERE lose=1 AND us_id=?", (call.message.chat.id,)).fetchone()[0] or 0
            total_bets_summ = cursor.execute("SELECT SUM(summa) FROM bets WHERE us_id=?", (call.message.chat.id,)).fetchone()[0] or 0
            join_date_str = cursor.execute("SELECT join_date FROM users WHERE us_id=?", (call.message.chat.id,)).fetchone()[0] or 0
            max_win = cursor.execute("SELECT MAX(summa) FROM bets WHERE win=1 AND us_id=?", (call.message.chat.id,)).fetchone()[0] or 0
            max_bet = cursor.execute("SELECT MAX(summa) FROM deposits WHERE us_id=?", (call.message.chat.id,)).fetchone()[0] or 0
            winning_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (call.message.chat.id,)).fetchone()[0] or 0
            balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (call.message.chat.id,)).fetchone()[0]
            
            winrate = calculate_winrate(winning_bets, total_bets)
            join_date = datetime.strptime(join_date_str, "%Y-%m-%d %H:%M:%S")
            formatted_date_str = join_date.strftime("%d.%m.%Y")        
        
        file = InputMediaPhoto(open("profile.png", 'rb'), f"""
<b>🥷 Профиль:

<blockquote>🤍 Баланс: <code>{balance:.2f}</code></blockquote>

<blockquote>🪪 Никнейм: {call.message.chat.first_name}
⚙️ Юзернейм: @{call.message.chat.username if call.message.chat.username else 'Нет'}
🆔 ID: {call.message.chat.id}</blockquote>

<blockquote>🏆 Winrate: <code>{winrate:.2f}%</code>
💸 Вы поставили: <code>{total_bets_summ:.2f}$</code> за <code>{total_bets}</code> игр
🏅 Максимальный выигрыш: <code>{max_win:.1f}$</code>
🎰 Максимальная ставка: <code>{max_bet:.1f}$</code>
📆 Дата регистрации: {formatted_date_str}</blockquote></b>""",reply_markup=profile())
        #file = InputMediaPhoto(open("profile.png", 'rb'), f"<b>💰 Пополнение баланса — CasaDeWin\n\n<blockquote>⬇️ Выберите способ пополнения:</blockquote></b>")
        await call.message.edit_media(file, reply_markup=profile())
    elif call.data == 'ref_panel':
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            total_refs = cursor.execute("SELECT COUNT(*) FROM users WHERE ref=?", (call.from_user.id,)).fetchone()[0]
            balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (call.from_user.id,)).fetchone()[0]
            ref_balance = cursor.execute("SELECT ref_balance FROM users WHERE us_id=?", (call.from_user.id,)).fetchone()[0]
            akuz = cursor.execute("SELECT akuz FROM users WHERE us_id=?", (call.from_user.id,)).fetchone()[0]
            zarabotok = cursor.execute("SELECT zarabotor FROM users WHERE us_id=?", (call.from_user.id,)).fetchone()[0]
            akuz_total = cursor.execute("SELECT akuz_total FROM users WHERE us_id=?", (call.from_user.id,)).fetchone()[0]
            ref_balance = float(ref_balance)
            ref_balance = f"{ref_balance:.2f}"
        balance_display = ref_balance if akuz == 1 else balance
        program_rules = ("• Вы получаете <code>15$</code> за <code>100</code> рефералов." if akuz == 1 else "• Вы получаете <code>10%</code> с каждого выигрыша своего реферала.")
        total_refs1 = akuz_total if akuz != 1 else total_refs
        bot_username = await bot.get_me()
        file = InputMediaPhoto(open(config.PROFILE_IMAGE, 'rb'), f"<b>🔗 Реферальная система:\n<blockquote>• Ваша реферальная ссылка:\nhttps://t.me/{bot_username.username}?start=ref_{call.from_user.id}\n• Количество рефералов: <code>{total_refs1}</code>\n• Баланс: <code>{balance_display}$</code></blockquote>\n\n❓ Как работает реферальная программа:\n<blockquote{program_rules}</blockquote></b>")
        await call.message.edit_media(file, reply_markup=ref(call.from_user.id))
    elif call.data == 'cashback':
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            cashback1 = cursor.execute("SELECT cashback FROM users WHERE us_id=?", (call.from_user.id,)).fetchone()[0]
        file = InputMediaPhoto(open(config.PROFILE_IMAGE, 'rb'), f"<b>⚡️ Кэш-бек система:\n<blockquote>• Баланс: <code>{cashback1:.2f}$</code></blockquote>\n\n❓ Как работает кэш-бек программа:\n<blockquote>• Вы будете получать <code>5%</code> с каждого проигрыша.</blockquote></b>")
        await call.message.edit_media(file, reply_markup=cashback())
    elif call.data == 'admin':
        await call.message.delete()
        if call.from_user.id in config.ADMINS:
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                total_users = float(cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0])
                maxisum = float(cursor.execute("SELECT max_amount FROM settings").fetchone()[0])

                total_bets = float(cursor.execute("SELECT COUNT(*) FROM bets").fetchone()[0]) or 0
                total_bets_summ = float(cursor.execute("SELECT SUM(summa) FROM bets").fetchone()[0]) or 0

                total_wins = float(cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1").fetchone()[0]) or 0
                total_wins_summ = float(cursor.execute("SELECT SUM(summa) FROM bets WHERE win=1").fetchone()[0]) or 0

                total_loses = float(cursor.execute("SELECT COUNT(*) FROM bets WHERE lose=1").fetchone()[0]) or 0
                total_loses_summ = float(cursor.execute("SELECT SUM(summa) FROM bets WHERE lose=1").fetchone()[0]) or 0

               # profit = float(calculate_profite(total_wins_summ, total_loses_summ))
                winrate = float(calculate_winrate_by_admin(total_wins, total_bets))
                balance = float(get_cb_balance())

                await call.message.answer(str(f"<b><blockquote>⚡️ Админ панель\n"
                               f"├ Баланс  - <code>{balance:.2f}</code> $\n"
                               f"├ Winrate - <code>{winrate:.2f}</code> %\n"
                               f"├ Пользователей - <code>{total_users}</code> шт.\n"
                               f"├ Макс.Ставка - <code>{maxisum:.2f}</code> $\n"
                               f"├ Общее кол-во ставок - <code>{total_bets}</code> шт. [<code>{total_bets_summ:.2f}</code> $]\n"
                               f"├ Выигрышей - <code>{total_wins}</code> шт. [<code>{total_wins_summ:.2f}</code> $]\n"
                               f"├ Проигрышей - <code>{total_loses}</code> шт. [<code>{total_loses_summ:.2f}</code> $]\n"
                               f"├ Прибыль <code></code> $</blockquote></b>"), reply_markup=admin())
    elif call.data == 'ping':
        response_list = ping('8.8.8.8', size=40, count=10)
        await call.answer(f"🏓 {response_list.rtt_avg_ms}ms", show_alert=True)
    elif call.data == 'change_summa':
        await call.answer()
        await call.message.edit_text("<b>Введите новую сумму минимального вывода:</b>", reply_markup=back_call("admin"))
        await states.ChangeSumma.start.set()
        await state.update_data(msg_id=call.message.message_id)

    elif call.data == 'change_invoice':
        if call.from_user.id in config.ADMINS:
            await call.answer()
            await call.message.edit_text("<b>🔗 Введите новую ссылку на счет:</b>", reply_markup=back_call("admin"))
            await states.ChangeInvoice.start.set()
            await state.update_data(msg_id=call.message.message_id)
    elif call.data == 'checks':
        headers = {"Crypto-Pay-API-Token": config.CRYPTOPAY_TOKEN}
        r = requests.get("https://pay.crypt.bot/api/getChecks", headers=headers).json()
        if r['ok'] == True:
            items = r['result']['items']
            for item in items:
                check_id = item['check_id']
                data = {'check_id': int(check_id)}
                r = requests.get("https://pay.crypt.bot/api/deleteCheck", data=data, headers=headers).json()
        await call.message.answer("Чеки удалены!", reply_markup=back_call("admin"))

    elif call.data == 'download_db':
        if call.from_user.id in config.ADMINS:
            await call.answer("⏳ Скачиваю...", show_alert=True)
            await call.message.answer_document(types.InputFile('db.db'), caption='<b>🗃️ База скачана!</b>')

    elif call.data == 'closed':
        await call.message.delete()
        keyb = InlineKeyboardMarkup(row_width=1).add(InlineKeyboardButton("🎲 Сделать ставку", url=config.BETS_LINK)) 
        await call.message.answer("<b>💎 Хочешь испытать удачу?\n\n<u>💰 Перейди в наш канал, сделай ставку и выиграй крупный приз в нашем каз*но!</u></b>", reply_markup=keyb)

    elif call.data.startswith("set_podkrut:"):
        if call.from_user.id in config.ADMINS:
            await call.answer()

            set_to = call.data.split(":")[1]
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE settings SET podkrut=?", (set_to,))
                conn.commit()

            try:
                await call.message.edit_reply_markup(reply_markup=podkrut())
            except Exception as e:
                print(e)

    elif call.data.startswith("set_ex:"):
        if call.from_user.id in config.ADMINS:
            await call.answer()

            set_to = call.data.split(":")[1]
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE settings SET ex=?", (set_to,))
                conn.commit()

            try:
                await call.message.edit_reply_markup(reply_markup=admin())
            except Exception as e:
                print(e)
    
    elif call.data.startswith("money_yes:"):
        userid = call.data.split(":")[1]
        if call.from_user.id in config.ADMINS:
            with sqlite3.connect('db.db') as conn:
                cursor = conn.cursor()
                sql = cursor.execute("SELECT * FROM queue WHERE us_id=?", (userid,)).fetchall()[0]
            cur = datetime.now()
            time = cur.strftime("%d.%m.%Y")
            time_hour = cur.strftime("%H:%M:%S")
            await call.message.edit_text(f'<b>✅ Заявка на вывод одобрена [{sql[3]}]!\n\n<blockquote>👤 Пользователь: <code>{userid}</code></blockquote>\n<blockquote>💳 Сумма: <code>{sql[1]:.2f}$</code></blockquote>\n<blockquote>⏰ Время одобрения: <code>{time}</code> в <code>{time_hour}</code></blockquote></b>')
            text_sql = 'cashback' if 'Кэш-бек' in sql[3] else 'ref_balance'
            with sqlite3.connect('db.db') as conn:
                cursor = conn.cursor()
                cursor.execute(f"UPDATE users SET {text_sql}={text_sql}-? WHERE us_id=?", (sql[1],userid,))
                cursor.execute("DELETE FROM queue WHERE us_id=?", (userid,))
                conn.commit()

    elif call.data.startswith("money_no:"):
        userid = call.data.split(":")[1]
        if call.from_user.id in config.ADMINS:
            with sqlite3.connect('db.db') as conn:
                cursor = conn.cursor()
                sql = cursor.execute("SELECT * FROM queue WHERE us_id=?", (userid,)).fetchall()[0]
            cur = datetime.now()
            time = cur.strftime("%d.%m.%Y")
            time_hour = cur.strftime("%H:%M:%S")
            await call.message.edit_text(f'<b>🚫 Заявка на вывод отклонена [{sql[3]}]!\n\n<blockquote>👤 Пользователь: <code>{userid}</code></blockquote>\n<blockquote>💳 Сумма: <code>{sql[1]:.2f}$</code></blockquote>\n<blockquote>⏰ Время отклонения: <code>{time}</code> в <code>{time_hour}</code></blockquote></b>')
            text_sql = 'cashback' if 'Кэш-бек' in sql[3] else 'ref_balance'
            with sqlite3.connect('db.db') as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM queue WHERE us_id=?", (userid,))
                conn.commit()
    elif call.data.startswith("set_knd:"):
        if call.from_user.id in config.ADMINS:

            set_to = call.data.split(":")[1]
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE settings SET fake1=?", (set_to,))
                conn.commit()

            try:
                await call.message.edit_reply_markup(reply_markup=admin())
            except Exception as e:
                print(e)
    elif call.data.startswith("set_fake:"):
        if call.from_user.id in config.ADMINS:

            set_to = call.data.split(":")[1]
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE settings SET fake=?", (set_to,))
                conn.commit()

            try:
                await call.message.edit_reply_markup(reply_markup=podkrut())
            except Exception as e:
                print(e)
    elif call.data == 'choice_money':
       # await call.message.delete()
        file = InputMediaPhoto(open("profile.png", 'rb'), f"<b>💰 Пополнение баланса — CasaDeWin\n\n<blockquote>⬇️ Выберите способ пополнения:</blockquote></b>")
        await call.message.edit_media(file, reply_markup=money_select())
    elif call.data.startswith("set_stop:"):
        if call.from_user.id in config.ADMINS:
            await call.answer()

            set_to = call.data.split(":")[1]
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE settings SET stop=?", (set_to,))
                conn.commit()

            if int(set_to) == 1:
                await bot.send_message(config.CHANNEL_ID, "<b>СТОП СТАВКИ!</b>")
            elif int(set_to) == 0:
                await bot.send_message(config.CHANNEL_ID, "<b>Играем дальше!</b>")

            try:
                await call.message.edit_reply_markup(reply_markup=admin())
            except Exception as e:
                print(e)
    elif call.data == 'control_podkrut':
         if call.from_user.id in config.ADMINS:
            with sqlite3.connect('db.db') as conn:
                cursor = conn.cursor()
                scum_summa = cursor.execute("SELECT scum FROM settings").fetchone()[0]
                range = cursor.execute("SELECT range FROM settings").fetchone()[0]
            await call.answer()
            await call.message.edit_text(f"<b>Панель-Подкрутки\n├ Скам-Сумма - {scum_summa}\n├ Диапозон - {range}</b>", reply_markup=podkrut())
    elif call.data == 'control_user':
        if call.from_user.id in config.ADMINS:
            await call.answer()
            await call.message.edit_text("<b>🔍 Отправьте @username или ID пользователя:</b>", reply_markup=back_call("admin"))
            await states.ControlUser.start.set()
            await state.update_data(msg_id=call.message.message_id)
    elif call.data == 'change_scum':
        await call.message.edit_text(f"<b>Введите новую Скам-Сумму:</b>", reply_markup=back_call("admin"))
        await states.ChangeScum.start.set()
        await state.update_data(msg_id=call.message.message_id)
    elif call.data == 'change_max':
        if call.from_user.id in config.ADMINS:
            await call.answer()
            await call.message.edit_text("<b>Введите новую сумму максимальной ставки:</b>", reply_markup=back_call("admin"))
            await states.ChangeMax.start.set()
            await state.update_data(msg_id=call.message.message_id)
    elif call.data == 'check_name':
        name = call.from_user.first_name
        if config.USERNAME_LINK in name:
            await call.answer("✅", show_alert=True)
        else:
            await call.answer("❌ Вы не выполнили условия!", show_alert=True)
    elif call.data == 'change_range':
        if call.from_user.id in config.ADMINS:
            await call.answer()
            await call.message.edit_text("<b>Введите новый диапозон:</b>", reply_markup=back_call("admin"))
            await states.ChangeRange.start.set()
            await state.update_data(msg_id=call.message.message_id)
    elif call.data.startswith('send_admin'):
        send = str(call.data.split(":")[1])
        ssend = 'ref_balance'
        back = 'cashback' if 'cashback' in send else 'ref_panel'
        with sqlite3.connect('db.db') as conn:
            cursor = conn.cursor()
            summa = cursor.execute(f"SELECT {ssend} FROM users WHERE us_id=?", (call.message.chat.id, )).fetchone()[0]
            summ = 15
            sql = cursor.execute("SELECT * FROM queue WHERE us_id=?", (call.message.chat.id,)).fetchall()
            if summa <= summ:
                file = InputMediaPhoto(open("vsdos.png", 'rb'), f"<b>♦️ У вас недостаточно средств!\n<blockquote>• Минимальный вывод от {summ}$</blockquote></b>")
                await call.message.edit_media(file, reply_markup=back_call(f'{back}'))
            else:
                if not sql:
                    file = InputMediaPhoto(open("vsdos.png", 'rb'), f"<b>Отправьте сумму вывода (от {summ}$)</b>")
                    await call.message.edit_media(file, reply_markup=back_call(f'{back}'))
                    await states.SendAdmin.start.set()
                    await state.update_data(msg_id=call.message.message_id)
                    await state.update_data(send=ssend)
                    await state.update_data(userid=call.message.chat.id)  
                else:
                    file = InputMediaPhoto(open("vsdos.png", 'rb'), f"<b>♦️ Вы уже подали заявку!</b>")
                    await call.message.edit_media(file, reply_markup=back_call(f'{back}'))
    elif call.data.startswith("control_user:"):
        if call.from_user.id in config.ADMINS:
            userid = call.data.split(":")[1]
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                user = cursor.execute("SELECT * FROM users WHERE us_id=?", (userid,)).fetchone()
            await call.answer()
            await call.message.edit_text(f"<b>Пользователь {user[2]}</b>", reply_markup=control(user[0]))
    elif call.data.startswith("empty_ref:"):
        if call.from_user.id in config.ADMINS:
            userid = call.data.split(":")[1]
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET ref_balance=0 WHERE us_id=?", (userid,))
                conn.commit()
            await call.answer("Анулирован!", show_alert=True)
    elif call.data.startswith("empty_cashback:"):
        if call.from_user.id in config.ADMINS:
            userid = call.data.split(":")[1]
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET cashback=0 WHERE us_id=?", (userid,))
                conn.commit()
            await call.answer("Анулирован!", show_alert=True)
    elif call.data.startswith("give_balance:"):
        if call.from_user.id in config.ADMINS:
            userid = call.data.split(":")[1]
            await call.message.answer("Напишите сумму которую хотите выдать: ")
            await states.GiveBalance.start.set()
            await state.update_data(user_id=userid)
    elif call.data.startswith("send_message:"):
        if call.from_user.id in config.ADMINS:
            userid = call.data.split(":")[1]
            await call.answer()
            await call.message.edit_text("<b>Введите текст который хотите отправить пользователю:</b>", reply_markup=back_call(f"control_user:{userid}"))
            await states.SendMessage.start.set()
            await state.update_data(user_id=userid)
            await state.update_data(msg_id=call.message.message_id)
    elif call.data == 'withdraw_balance':
        try:
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (call.message.chat.id,)).fetchone()[0]
            if balance >= 0.10: 
                cursor.execute("UPDATE users SET balance=0 WHERE us_id=?", (call.message.chat.id,))
                conn.commit()
                cb_balance = float(get_cb_balance())
                if cb_balance >= balance:
                    check = await create_check(balance, call.message.chat.id)
                    kb = InlineKeyboardMarkup()
                    kb.add(InlineKeyboardButton("💵 Забрать деньги", url=check))
                    await call.message.answer(f"✅ Ваши {balance} готовы к выплате!\n""Нажмите кнопку ниже, чтобы получить:",reply_markup=kb)
                else:
                    kb = InlineKeyboardMarkup()
                    kb.add(InlineKeyboardButton("📞 Написать администратору", url=config.OWNER_LINK))
                    await call.message.answer("⚠️ Автоматическая выплата временно недоступна.\n""Пожалуйста, обратитесь к администратору для ручной обработки.",reply_markup=kb)
            else:
                await call.message.answer(f"🚫 Минимальная сумма вывода — 0.10. Ваш баланс: {balance}")
        except Exception as e:
            await call.message.answer("🔧 Ошибка при обработке запроса. Попробуйте позже.")
            print(e)
    elif call.data == 'popol':
        if call.from_user.id in config.ADMINS:
            await call.answer()
            balance = get_cb_balance()
            balance = float(balance)
            balance2 = max(balance - 0.01, 0)
            await call.message.edit_text(f"<b>📤 Введите сумму на которую хотите пополнить казну:</b>", reply_markup=back_call("admin"))
            await states.Deposit.start.set()
            await state.update_data(msg_id=call.message.message_id)
    elif call.data == 'broadcast':
        if call.from_user.id in config.ADMINS:
            await call.answer()
            await call.message.edit_text("<b>📣 Введите текст для рассылки</b>", reply_markup=back_call("admin"))
            await states.Broadcast.start.set()
            await state.update_data(msg_id=call.message.message_id)
    elif call.data == 'withdraw':
        await call.message.edit_text("<b>📤 Введите сумму которую вы хотите вывести, от 0.2$</b>", reply_markup=back_call("admin"))
        await states.Withdraw.start.set()
        await state.update_data(msg_id=call.message.message_id)
    elif call.data == 'upload':
        await call.message.edit_text("<b>🗄 Отправьте файл БД для его загрузки на сервер.</b>", reply_markup=back_call("admin"))
        await states.Upload.start.set()
    elif call.data == "control_contest":
        kb1 = InlineKeyboardMarkup(row_width=2)
        kb1.add(InlineKeyboardButton("🎉 Создать новый", callback_data='create_contest'), InlineKeyboardButton("Завершить все активные ❌", callback_data='end_all_active'))
        kb1.add(InlineKeyboardButton("◀️ Назад", callback_data='admin'))
        await call.message.edit_text("<b>📊 Система конкурсов</b>",reply_markup=kb1)
    elif call.data.startswith("akuz:"):
        set_to = call.data.split(":")[1]
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET akuz=? WHERE us_id=?", (set_to, call.message.chat.id,))
            conn.commit()
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            total_refs = cursor.execute("SELECT COUNT(*) FROM users WHERE ref=?", (call.message.chat.id,)).fetchone()[0]
            balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (call.message.chat.id,)).fetchone()[0]
            ref_balance = cursor.execute("SELECT ref_balance FROM users WHERE us_id=?", (call.message.chat.id,)).fetchone()[0]
            akuz = cursor.execute("SELECT akuz FROM users WHERE us_id=?", (call.message.chat.id,)).fetchone()[0]
            zarabotok = cursor.execute("SELECT zarabotor FROM users WHERE us_id=?", (call.message.chat.id,)).fetchone()[0]
            ref_balance = float(ref_balance)
            ref_balance = f"{ref_balance:.2f}"
        bot_username = await bot.get_me()
        ref_link = f"<b>https://t.me/{bot_username.username}?start=ref_{call.message.chat.id}</b>"

        balance_display = ref_balance if akuz == 1 else balance
        program_rules = ("• Вы получаете <code>15$</code> за <code>100</code> рефералов." if akuz == 1 else "• Вы получаете <code>10%</code> с каждого проигрыша своего реферала.")
        await call.message.delete()

        message_text = (
            f"<b>🫂 Реферальная программа</b>\n\n"
            f"<blockquote>"
            f"<b>• Ваша реферальная ссылка:</b>\n{ref_link}\n\n"
            f"<b>• Количество рефералов:</b> <code>{total_refs}</code>\n"
            f"<b>• Баланс:</b> <code>{balance_display}$</code>\n"
            f"<b>• Заработано:</b> <code>{zarabotok:.2f}$</code>"
            f"</blockquote>\n\n"
            f"<b>❓ Как работает реферальная программа:</b>\n"
            f"<blockquote><b>{program_rules}</b></blockquote>"
        )
        await call.message.answer_photo(open("ref.png", 'rb'), message_text, reply_markup=ref(call.message.chat.id))
    elif call.data == 'end_all_active':
        with sqlite3.connect('db.db') as conn:
            cursor = conn.cursor()
            contests = cursor.execute("SELECT * FROM contests WHERE end=0").fetchall()
        if contests:
            for contest in contests:
                with sqlite3.connect("db.db") as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE contests SET end=1 WHERE id=?", (contest[0],))
                    conn.commit()
                await call.message.answer(f"<b>📊 Конкурс №{contest[0]} завершён!</b>")
    elif call.data == 'create_contest':
        await call.message.edit_text("<b>🎉 Выберите тип конкурса</b>", reply_markup=contects())
    elif call.data == 'sudomoney':
        keyboard = InlineKeyboardMarkup()
        keyboard.add(InlineKeyboardButton(text="Счет", url=config.BET_OPLATA))
        keyboard.add(InlineKeyboardButton("Назад", callback_data='choice_money'))
        file = InputMediaPhoto(open("profile.png", 'rb'), 
f"<b>🚀  Пополнение баланса CryptoBot\n\n"
f"<blockquote>🔒 Включите пересылку сообщений для всех:\n"
f"Настройки → Конфиденциальность → Пересылка сообщений → Все</blockquote>\n\n"
f"<blockquote>1️⃣ Нажмите кнопку ниже и выберите сумму\n"
f"2️⃣ Оплатите без комментария к платежу\n"
f"3️⃣ Баланс в $ пополнится автоматически</blockquote></b>",reply_markup=keyboard)
        await call.message.edit_media(file, reply_markup=keyboard)
    elif call.data == 'big_stavka':
        msg = await call.message.edit_text("<b>🎉 Создать конкурс</b>\n\nОтправьте сумму выигрыша", reply_markup=back_call("admin"))
        await states.Contest.start.set()    
        await state.update_data(msg_id=msg.message_id)
    elif call.data.startswith("game:"):
        game = call.data.split(":")[1]
        await call.message.edit_reply_markup(reply_markup=kb_bet(game))
    elif call.data.startswith("bet:"):
        bet = call.data.split(":")[1]
        with sqlite3.connect('db.db') as conn:
            cursor = conn.cursor()
            balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (call.message.chat.id,)).fetchone()[0]
        msg = await call.message.edit_text(f'<b>Исход: {bet}\n\n🏛️ Введите сумму ставки для игры.\n\n<blockquote>🤍 Баланс: <code>{balance:.2f}</code>\n🔒 Минимум: <code>0.2$</code></blockquote></b>', reply_markup=bet_bot())
        await states.Bet.start.set()
        await state.update_data(bet=bet)
        await state.update_data(msg=msg.message_id)
    elif call.data.startswith("nogive_balace"):
        if call.from_user.id in config.ADMINS:
            userid = call.data.split(":")[1]
            await call.message.answer("Напишите сумму которую хотите выдать: ")
            await states.NoGiveBalance.start.set()
            await state.update_data(user_id=userid)
    elif call.data == 'select_game':
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (call.message.chat.id,)).fetchone()[0]
        await call.message.edit_text(f"💰Баланс: {balance:.2f}$", reply_markup=games())
    elif call.data == "adminss":
        file = InputMediaPhoto(open("profile.png", 'rb'), "<b>💳 Пополнение баланса картой\n\n<blockquote>1️⃣ Напиши в поддержку — @CasaSupportBot\n2️⃣ Укажи желаемую сумму пополнения\n3️⃣ Получи реквизиты и произведи оплату</blockquote>\n\n🔄 После подтверждения — средства будут зачислены в течение 5 минут.</b>")
        await call.message.edit_media(file, reply_markup=back_call("choice_money"))
    elif call.data == "update_contest":
        try:
            contests = get_all_contests()
            text1 = None
            if contests:
                for contest in contests:
                    contest1 = get_contest(contest[0]) 
                    top1, top1_summa = contest1[2], contest1[3]
                    top2, top2_summa = contest1[4], contest1[5]
                    top3, top3_summa = contest1[6], contest1[7]
                    if not top1:
                        text1 = ""
                    elif not top2:
                        text1 = f"<blockquote>№ 1\nИгрок: <b>{top1}</b>\nСумма: <b>{top1_summa:.1f}$</b></blockquote>\n"
                    elif not top3:
                        text1 = f"<blockquote>№ 1\nИгрок: {top1}\nСумма: <b>{top1_summa:.1f}$</b>\n\n№ 2\nИгрок: <b>{top2}</b>\nСумма: <b>{top2_summa:.1f}$</b></blockquote>\n"
                    else:
                        text1 = f"<blockquote>№ 1\nИгрок: <b>{top1}</b>\nСумма: <b>{top1_summa:.1f}$</b>\n\n№ 2\nИгрок: <b>{top2}</b>\nСумма: <b>{top2_summa:.1f}$</b>\n\n№ 3\nИгрок: <b>{top3}</b>\nСумма: <b>{top3_summa:.1f}$</b></blockquote>\n"

                    kb2 = types.InlineKeyboardMarkup()
                    kb2.add(types.InlineKeyboardButton(text="🔃 Обновить топ", callback_data='update_contest'))
                    kb2.add(types.InlineKeyboardButton(text="⚡ Сделать ставку", url=config.BET_URL))
                    moscow_tz = pytz.timezone('Europe/Moscow')

                    cur = moscow_tz.localize(datetime.now())
                    time = cur.strftime("%d.%m.%Y")
                    time_hour = cur.strftime("%H:%M:%S")
                    await call.message.edit_text(f"""<b>[🎰] Конкурс от <i>{config.CASINO_NAME}</i> на самую крупную ставку!

💰 Выигрыш: <code>{contest[1]}$</code>           

💸 Суть конкурса сделать самую крупную ставку до 00:00</b>

<i>Наш топ ⤵️</i>
{text1}
<b>⏱ Дата последнего обновления - <code>{time} в {time_hour}</code></b>""",reply_markup=kb2)
        except Exception as e:
            print(e)

    else:
        await call.answer()

# Вывод казны
@dp.message_handler(state=states.Withdraw.start)
async def withdraw_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    msg_id = data.get('msg_id')
    await bot.delete_message(message.chat.id, msg_id)
    try:
        summa = float(message.text)
        if summa < float(0.2):
            await message.answer("<blockquote><b>❌ Сумма меньше 0.2$!</b></blockquote>", reply_markup=back_call("admin"))
            await message.delete()
            return
        else:
            cb_balance = get_cb_balance()
            if float(cb_balance) < summa:
                await message.answer("<blockquote><b>❌ В казне не достаточно средств!</b></blockquote>", reply_markup=back_call("admin"))
                await message.delete()
                return
            else:
                if summa >= float(1.12):
                    await state.finish()
                    await transfer(summa, message.from_user.id)
                    await message.answer("<blockquote><b>💠 Средства были выведены на ваш счет!</b></blockquote>", reply_markup=back_call("admin"))
                    await message.delete()
                    return
                elif summa >= float(0.2):
                    await state.finish()
                    check = await create_check(summa, message.from_user.id)
                    keyb = InlineKeyboardMarkup(row_width=1).add(InlineKeyboardButton("Забрать средства", url=check), InlineKeyboardButton("◀️ Назад", callback_data='admin'))
                    await message.answer("<blockquote><b>💠 Успешно! Заберите чек ниже</b></blockquote>", reply_markup=keyb)
                    await message.delete()
                    return
                else:
                    await message.answer("<blockquote><b>❌ Неизвестная ошибка!</b></blockquote>", reply_markup=back_call("admin"))
                    await message.delete()
                    return
    except:
        await message.answer("<blockquote><b>❌ Вводить сумму надо числами!</b></blockquote>", reply_markup=back_call("admin"))
        await message.delete()
        return
@dp.message_handler()
async def bth_handler(message: types.Message):


    #global kb
    if message.text == '🥷 Профиль':
        with sqlite3.connect('db.db') as conn:
            cursor = conn.cursor()
            winning_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (message.from_user.id,)).fetchone()[0] or 0
                

            total_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE us_id=?", (message.chat.id,)).fetchone()[0] or 0
            total_wins = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (message.chat.id,)).fetchone()[0] or 0
            total_lose = cursor.execute("SELECT COUNT(*) FROM bets WHERE lose=1 AND us_id=?", (message.chat.id,)).fetchone()[0] or 0
            total_bets_summ = cursor.execute("SELECT SUM(summa) FROM bets WHERE us_id=?", (message.chat.id,)).fetchone()[0] or 0
            join_date_str = cursor.execute("SELECT join_date FROM users WHERE us_id=?", (message.chat.id,)).fetchone()[0] or 0
            max_win = cursor.execute("SELECT MAX(summa) FROM bets WHERE win=1 AND us_id=?", (message.chat.id,)).fetchone()[0] or 0
            max_bet = cursor.execute("SELECT MAX(summa) FROM deposits WHERE us_id=?", (message.chat.id,)).fetchone()[0] or 0
            winning_bets = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1 AND us_id=?", (message.chat.id,)).fetchone()[0] or 0
            balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (message.chat.id,)).fetchone()[0]
            
            winrate = calculate_winrate(winning_bets, total_bets)
            join_date = datetime.strptime(join_date_str, "%Y-%m-%d %H:%M:%S")
            formatted_date_str = join_date.strftime("%d.%m.%Y")        
        
        await message.answer_photo(open("profile.png", 'rb'), f"""
<b>🥷 Профиль:

<blockquote>🤍 Баланс: <code>{balance:.2f}</code></blockquote>

<blockquote>🪪 Никнейм: {message.chat.first_name}
⚙️ Юзернейм: @{message.chat.username if message.chat.username else 'Нет'}
🆔 ID: {message.chat.id}</blockquote>

<blockquote>🏆 Winrate: <code>{winrate:.2f}%</code>
💸 Вы поставили: <code>{total_bets_summ:.2f}$</code> за <code>{total_bets}</code> игр
🏅 Максимальный выигрыш: <code>{max_win:.1f}$</code>
🎰 Максимальная ставка: <code>{max_bet:.1f}$</code>
📆 Дата регистрации: {formatted_date_str}</blockquote></b>""",reply_markup=profile())
    
    elif message.text == '🫂 Реферальная Программа':
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            total_refs = cursor.execute("SELECT COUNT(*) FROM users WHERE ref=?", (message.from_user.id,)).fetchone()[0]
            balance = cursor.execute("SELECT balance FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
            ref_balance = cursor.execute("SELECT ref_balance FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
            akuz = cursor.execute("SELECT akuz FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
            zarabotok = cursor.execute("SELECT zarabotor FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
            akuz_total = cursor.execute("SELECT akuz_total FROM users WHERE us_id=?", (message.from_user.id,)).fetchone()[0]
            ref_balance = float(ref_balance)
            ref_balance = f"{ref_balance:.2f}"
        bot_username = await bot.get_me()

        ref_link = f"<b>https://t.me/{bot_username.username}?start=ref_{message.from_user.id}</b>"

        balance_display = ref_balance if akuz == 1 else balance
        program_rules = ("• Вы получаете <code>15$</code> за <code>100</code> рефералов." if akuz == 1 else "• Вы получаете <code>10%</code> с каждого выигрыша своего реферала.")
        total_refs1 = akuz_total if akuz != 1 else total_refs

        message_text = (
            f"<b>🫂 Реферальная программа</b>\n\n"
            f"<blockquote>"
            f"<b>• Ваша реферальная ссылка:</b>\n{ref_link}\n\n"
            f"<b>• Количество рефералов:</b> <code>{total_refs1}</code>\n"
            f"<b>• Баланс:</b> <code>{balance_display}$</code>\n"
            f"<b>• Заработано:</b> <code>{zarabotok:.2f}$</code>"
            f"</blockquote>\n\n"
            f"<b>❓ Как работает реферальная программа:</b>\n"
            f"<blockquote><b>{program_rules}</b></blockquote>"
        )
        await message.answer_photo(open("ref.png", 'rb'), message_text, reply_markup=ref(message.from_user.id))

    elif message.text == '🎰 Играть':
        keyb = InlineKeyboardMarkup(row_width=1).add(InlineKeyboardButton("🎲 Сделать ставку", url=config.BETS_LINK)) 
        await message.answer("<b>🎮 Выберите игру, на которую хотите сделать ставку\n\nПосле оплаты, Ваша ставка сыграет в нашем канале</b>", reply_markup=games())
    elif message.text == '💭 Информация':
        await message.answer_photo(open("about.png", 'rb'),f"<b>💭 Информация о проекте <a href='{config.BETS_LINK}'>{config.CASINO_NAME}</a></b>", reply_markup=info())
    elif message.text == "🚀 Админ-Панель":
        if message.chat.id in config.ADMINS:
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                total_users = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]
                maxisum = cursor.execute("SELECT max_amount FROM settings").fetchone()[0]
                maxisum = float(maxisum) if maxisum is not None else 0.0  

                total_bets = cursor.execute("SELECT COUNT(*) FROM bets").fetchone()[0]
                total_bets_summ = cursor.execute("SELECT SUM(summa) FROM bets").fetchone()[0]
                total_bets_summ = float(total_bets_summ) if total_bets_summ is not None else 0.0  

                total_wins = cursor.execute("SELECT COUNT(*) FROM bets WHERE win=1").fetchone()[0]
                total_wins_summ = cursor.execute("SELECT SUM(summa) FROM bets WHERE win=1").fetchone()[0]
                total_wins_summ = float(total_wins_summ) if total_wins_summ is not None else 0.0 

                total_loses = cursor.execute("SELECT COUNT(*) FROM bets WHERE lose=1").fetchone()[0]
                total_loses_summ = cursor.execute("SELECT SUM(summa) FROM bets WHERE lose=1").fetchone()[0]
                total_loses_summ = float(total_loses_summ) if total_loses_summ is not None else 0.0 

                winrate = float(calculate_winrate_by_admin(total_wins, total_bets)) if total_bets > 0 else 0.0
                balance = float(get_cb_balance()) if get_cb_balance() is not None else 0.0  
                await message.answer(f"<b><blockquote>⚡️ Админ панель\n"
                      f"├ Баланс  - <code>{balance:.2f}</code> $\n"
                      f"├ Winrate - <code>{winrate:.2f}</code> %\n"
                      f"├ Пользователей - <code>{total_users}</code> шт.\n"
                      f"├ Макс.Ставка - <code>{maxisum:.2f}</code> $\n"
                      f"├ Общее кол-во ставок - <code>{total_bets}</code> шт. [<code>{total_bets_summ:.2f}</code> $]\n"
                      f"├ Выигрышей - <code>{total_wins}</code> шт. [<code>{total_wins_summ:.2f}</code> $]\n"
                      f"├ Проигрышей - <code>{total_loses}</code> шт. [<code>{total_loses_summ:.2f}</code> $]</blockquote></b>",
                      reply_markup=admin())
           

        


# Сам код твоего бота измененный мною
def parse_message(message: types.Message):
    status = cursor.execute("SELECT ex FROM settings").fetchone()[0]

    # Надежный способ получения через entities ниже

    if message.entities:
        if message.entities[0].user:
            user = message.entities[0].user
            name = user.full_name
            name = re.sub(r'@[\w]+', '*****', name) if '@' in name else name
            msg_text = message.text.removeprefix(name).replace("🪙", "")
            user_id = int(user.id)
            asset = msg_text.split("отправил(а)")[1].split()[1]
            amount = float(msg_text.split("отправил(а)")[1].split()[0].replace(',', ""))

            if status == 1:
                amount = float(amount) * 1.1

            if '💬' in message.text:
                comment = message.text.split("💬 ")[1].lower()
                game = comment.replace("ё", "е").replace("ное", "").replace("куб", "").replace('орёл', 'орел')
            else:
                comment = None
                game = None

            return {
                'id': user_id,
                'name': name,
                'usd_amount': amount,
                'asset': asset,
                'comment': game,
                'game': comment
            }



def parse_bot(name, comment, amount, us_id):
    with sqlite3.connect('db.db') as conn:
        cursor = conn.cursor()
        status = cursor.execute("SELECT ex FROM settings").fetchone()[0]

        name = re.sub(r'@[w]+', '@t3ther_cube', name) if '@' in name else name
        user_id = int(us_id)

        if status == 1:
            amount = float(amount) * 1.1
            
        return {
            'id': user_id,
            'name': name,
            'usd_amount': amount,
            'comment': comment,
        }


def create_keyboard1(check=None, summa=None):
    keyboard = InlineKeyboardMarkup(row_width=1)
   # bot_username = await bot.get_me()
   # bot_username = bot_username.username
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        bet_url = cursor.execute("SELECT invoice_link FROM settings").fetchone()[0]
    if check == None and summa == None:
        game_bet = InlineKeyboardButton("🎰 Играть через платформу", url=f'https://t.me/CasaDeWin_Bot?start=game')
        bet_button = InlineKeyboardButton("⚡ Сделать ставку!", url=bet_url)
        info_button = InlineKeyboardButton("❓ Как сделать ставку", url=config.RULES_LINK)
        keyboard.add(game_bet, bet_button, info_button)
    else:
        claim_check = InlineKeyboardButton(f"🎁 Забрать {summa:.2f}$", url=check)
        game_bet = InlineKeyboardButton("🎰 Играть через платформу", url=f'https://t.me/CasaDeWin_Bot?start=game')
        bet_button = InlineKeyboardButton("⚡ Сделать ставку!", url=bet_url)
        info_button = InlineKeyboardButton("❓ Как сделать ставку", url=config.RULES_LINK)
        keyboard.add(game_bet, bet_button, info_button)
    return keyboard

def create_keyboard(check=None, summa=None):
    keyboard = InlineKeyboardMarkup(row_width=1)
   # bot_username = await bot.get_me()
   # bot_username = bot_username.username
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        bet_url = cursor.execute("SELECT invoice_link FROM settings").fetchone()[0]
    if check == None and summa == None:
        game_bet = InlineKeyboardButton("🎰 Играть через платформу", url=f'https://t.me/CasaDeWin_Bot?start=game')
        bet_button = InlineKeyboardButton("⚡ Сделать ставку!", url=bet_url)
        info_button = InlineKeyboardButton("❓ Как сделать ставку", url=config.RULES_LINK)
        keyboard.add(bet_button, info_button)
    else:
        claim_check = InlineKeyboardButton(f"🎁 Забрать {summa:.2f}$", url=check)
        game_bet = InlineKeyboardButton("🎰 Играть через платформу", url=f'https://t.me/CasaDeWin_Bot?start=game')
        bet_button = InlineKeyboardButton("⚡ Сделать ставку!", url=bet_url)
        info_button = InlineKeyboardButton("❓ Как сделать ставку", url=config.RULES_LINK)
        keyboard.add(claim_check, bet_button, info_button)
    return keyboard

async def send_result_message(result, parsed_data, dice_result, coefficient, us_id, msg_id):
    await contestss(parsed_data['usd_amount'], parsed_data['name'])
    emoji, winning_values = DICE_CONFIG[parsed_data['comment']]
    bot_username = await bot.get_me()
    bot_username = bot_username.username
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM queue WHERE us_id=?", (parsed_data['id'],))
        conn.commit()
    amount = float(parsed_data['usd_amount'])
    if 'камень' in parsed_data['comment'] or 'ножницы' in parsed_data['comment'] or 'бумага' in parsed_data['comment']:
        choose = ['✋', '👊', '✌️']
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            podkrut = cursor.execute('SELECT fake1 FROM settings').fetchone()[0] 
        if podkrut == 1:
            if 'камень' in parsed_data['comment']:
                choice = "✋"
            elif 'ножницы' in parsed_data['comment']:
                choice = "👊"
            elif 'бумага' in parsed_data['comment']:
                choice = "✌️"

            await asyncio.sleep(1)
            msg_dice = await bot.send_message(config.CHANNEL_ID, text=choice)
            dice_value = msg_dice.text
            result = dice_value in winning_values
        else:
            choose = ['✋', '👊', '✌️']
            choice = random.choice(choose)
            await asyncio.sleep(1)
            msg_dice = await bot.send_message(config.CHANNEL_ID, text=choice)
            dice_value = msg_dice.text
            result = dice_value in winning_values

        if dice_value in winning_values:
            result = True
        elif dice_result == dice_value:
            summa = float(parsed_data['usd_amount']) * (70 / 100)
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, parsed_data['id'],))
                conn.commit()
            keyboard = create_keyboard(f"https://t.me/{bot_username}?start=withdraw", summa)
            msg = (
f"<b>[🖤] Ничья в доме!\n\n"
f"<blockquote>🎲 Удача сегодня на твоей стороне, просто сделай ставку повторно</blockquote>\n\n"
f"<blockquote>💸 Деньги были возвращены с комиссией 30%</blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote></b>")
            await bot.send_photo(config.CHANNEL_ID, open("draw.jpeg", 'rb'), msg, reply_markup=keyboard)
            return msg, keyboard
        else:
            result = False
            
    
    if 'огонь' in parsed_data['comment'] or 'клевер' in parsed_data['comment'] or 'вода' in parsed_data['comment']:
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            podkrut = cursor.execute('SELECT fake1 FROM settings').fetchone()[0] 
        if podkrut == 1:
            if 'огонь' in parsed_data['comment']:
                choice = ["🔥",'🌧']
            elif 'клевер' in parsed_data['comment']:
                choice = ["🍀", "🌧"]
            elif 'вода' in parsed_data['comment']:
                choice = ['🍀','🌧']
            await asyncio.sleep(1)
            choices = random.choice(choice)
            msg_dice = await bot.send_message(config.CHANNEL_ID, text=choices)
            dice_value = msg_dice.text
            result = dice_value in winning_values
        else:
            choose = ['🔥', '🍀', '🌧']
            choice = random.choice(choose)
            await asyncio.sleep(1)
            msg_dice = await bot.send_message(config.CHANNEL_ID, text=choice)
            dice_value = msg_dice.text
        if dice_result == dice_value:
            summa = float(parsed_data['usd_amount']) * (70 / 100)
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, parsed_data['id'],))
                conn.commit()
            keyboard = create_keyboard(f"https://t.me/{bot_username}?start=withdraw", summa)
            msg = (
f"<b>[🖤] Ничья в доме!\n\n"
f"<blockquote>🎲 Удача сегодня на твоей стороне, просто сделай ставку повторно</blockquote>\n\n"
f"<blockquote>💸 Деньги были возвращены с комиссией 30%</blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote></b>")
            await bot.send_photo(config.CHANNEL_ID, open("draw.jpeg", 'rb'), msg, reply_markup=keyboard)
            return msg, keyboard
        elif dice_value in winning_values:
            result = True
        else:
            result = False



    if 'победа 1' in parsed_data['comment'] or 'п1' in parsed_data['comment'] or 'победа 2' in parsed_data['comment'] or 'п2' in parsed_data['comment'] or 'ничья' in parsed_data['comment']:
        dice1 = dice_result
        await asyncio.sleep(1)
        dice2 = await bot.send_dice(config.CHANNEL_ID, emoji=emoji)
        dice2 = dice2.dice.value

        if dice1 > dice2:
            if 'победа 1' in parsed_data['comment'] or 'п1' in parsed_data['comment']:
                result = True
            else:
                result = False
        elif dice1 < dice2:
            if 'победа 2' in parsed_data['comment'] or 'п2' in parsed_data['comment']:
                result = True
            else:
                result = False
        elif dice1 == dice2:
            if 'ничья' in parsed_data['comment']:
                result = True
            else:
                result = False

    if 'пвп' in parsed_data['comment']:
        dice1 = dice_result
        await asyncio.sleep(1)
        bot_dice1 = await bot.send_dice(config.CHANNEL_ID, emoji=emoji)
        bot_dice1 = bot_dice1.dice.value

        player = dice1
        bot_result = bot_dice1

        if player > bot_result:
            result = True
        elif player < bot_result:
            result = False
        elif player == bot_result:
            summa = float(parsed_data['usd_amount']) * (70 / 100)
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, parsed_data['id'],))
                conn.commit()
            keyboard = create_keyboard(f"https://t.me/{bot_username}?start=withdraw", summa)
            msg = (
f"<b>[🖤] Ничья в доме!\n\n"
f"<blockquote>🎲 Удача сегодня на твоей стороне, просто сделай ставку повторно</blockquote>\n\n"
f"<blockquote>💸 Деньги были возвращены с комиссией 30%</blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote></b>")
            await bot.send_photo(config.CHANNEL_ID, open("draw.jpeg", 'rb'), msg, reply_markup=keyboard)
            return msg, keyboard

    if parsed_data['comment'] in ['2б', '2м', '2 больше', '2 меньше']:
        dice1 = dice_result
        await asyncio.sleep(1)
        dice2 = await bot.send_dice(config.CHANNEL_ID, emoji=emoji)
        dice2 = dice2.dice.value

        resultat1 = None
        resultat2 = None

        if int(dice1) in [4, 5, 6]:
            resultat1 = 'more'
        else:
            resultat1 = 'less'

        if int(dice2) in [4, 5, 6]:
            resultat2 = 'more'
        else:
            resultat2 = 'less'

        if resultat1 == 'more' and resultat2 == 'more':
            if parsed_data['comment'] in ['2б', '2 больше']:
                result = True
            else:
                result = False
        elif resultat1 == 'less' and resultat2 == 'less':
            if parsed_data['comment'] in ['2м', '2 меньше']:
                result = True
            else:
                result = False
        else:
            result = False

    if result:
        usd_amount = parsed_data['usd_amount']
        usd_amount = float(usd_amount)
        add_ref = usd_amount * (0.05 / 100)
        minus_cashback = usd_amount * (0.06 / 100)

        if 'плинко' in parsed_data['comment']:
            if dice_result == 4:
                winning_amount_usd = float(parsed_data['usd_amount'] * 1.4)
            elif dice_result == 5:
                winning_amount_usd = float(parsed_data['usd_amount'] * 1.6)
            elif dice_result == 6:
                winning_amount_usd = float(parsed_data['usd_amount'] * 1.9)
        else:
            winning_amount_usd = float(parsed_data['usd_amount']) * coefficient


        
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO bets(us_id, summa, win) VALUES(?, ?, 1)", (parsed_data['id'], winning_amount_usd,))
            cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (winning_amount_usd, parsed_data['id'],))
            conn.commit()
            akuz = cursor.execute("SELECT akuz FROM users WHERE us_id=?", (parsed_data['id'],)).fetchone()[0]
            ref = cursor.execute("SELECT ref FROM users WHERE us_id=?", (parsed_data['id'],)).fetchone()[0]
            if not ref:
                pass
            else:
                if akuz == 0:
                    cursor.execute("UPDATE users SET zarabotor=zarabotor+? WHERE us_id=?", (add_ref,ref,))
                    cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (add_ref,ref,))
                    conn.commit()
                    await bot.send_message(ref, f"<b>🏛️ C <a href='tg://user?id={parsed_data['id']}'>реферала </a> вы получаете {add_ref:.2f}$ — а можешь миллионы!\n\n<blockquote>Один реф — хорошо. Больше рефов — больше денег. Зови ещё!</blockquote></b>")
                    winning_amount_usd = float(parsed_data['usd_amount']) * (coefficient - 0.10)


            keyboard = create_keyboard(f"https://t.me/{bot_username}?start=withdraw", winning_amount_usd)
            result_message = (
                f"<b>[🤍] Победа в доме!</b>\n\n"
                f"<blockquote><b>💸 CaseDeWin поздравляет с выигрышем {winning_amount_usd:.2f}$!</b></blockquote>\n\n"
                f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote>"
            )
    else:
        usd_amount = parsed_data['usd_amount']
        usd_amount = float(usd_amount)
        add_cashback = usd_amount * (6 / 100)
        add_ref = usd_amount * (15 / 100)

        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO bets(us_id,summa,lose) VALUES(?,?,1)", (parsed_data['id'],usd_amount,))
            akuz = cursor.execute("SELECT akuz FROM users WHERE us_id=?", (parsed_data['id'],)).fetchone()[0]
            conn.commit()
                #if akuz == 0:
                 #   cursor.execute("UPDATE users SET zarabotor=zarabotor+? WHERE us_id=?", (add_ref,ref,))
                  #  cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (add_ref,ref,))
                    #conn.commit()
                   # await bot.send_message(ref, f"<b>⚡ +15% (+{add_ref:.2f}$) от проигрыша вашего реферала</b>")
            if usd_amount > 5:
                cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (add_cashback,parsed_data['id'],))
                conn.commit()
                text = f"<blockquote><b>Вам начислен кэшбек в размере {add_cashback:.1f}$ на ваш кэшбек-счет в @{bot_username}</b></blockquote>\n\n"
            else: 
                text = ""


        keyboard = create_keyboard()
        result_message = (
            f"<b>[💔] Проигрыш в доме!</b>\n\n"
            f"<blockquote><i><b>{random_quote()}</b></i></blockquote>\n\n"
            f"{text}"
            f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote>"
        )

    return result_message, keyboard

async def send_result_message1(result, parsed_data, dice_result, coefficient, us_id, msg_id):
    await contestss(parsed_data['usd_amount'], parsed_data['name'])
    emoji, winning_values = DICE_CONFIG[parsed_data['comment']]
    bot_username = await bot.get_me()
    bot_username = bot_username.username
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM queue WHERE us_id=?", (parsed_data['id'],))
        conn.commit()
    amount = float(parsed_data['usd_amount'])
    if 'камень' in parsed_data['comment'] or 'ножницы' in parsed_data['comment'] or 'бумага' in parsed_data['comment']:
        choose = ['✋', '👊', '✌️']
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            podkrut = cursor.execute('SELECT podkrut FROM settings').fetchone()[0] 
        if podkrut == 1:
            if 'камень' in parsed_data['comment']:
                choice = "✋"
            elif 'ножницы' in parsed_data['comment']:
                choice = "👊"
            elif 'бумага' in parsed_data['comment']:
                choice = "✌️"
            await asyncio.sleep(1)
            dice2 = await bot.send_message(parsed_data['id'], text=choice)
            dice_value = dice2.text
        else:
            choose = ['✋', '👊', '✌️']
            choice = random.choice(choose)
            await asyncio.sleep(1)
            dice2 = await bot.send_message(parsed_data['id'], text=choice)
            dice_value = dice2.text
        await bot.forward_message(config.CHANNEL_ID, from_chat_id=us_id, message_id=dice2.message_id)

        dice1 = dice_result

        if dice_value in winning_values:
            result = True
        elif dice1 == dice_value:
            summa = float(parsed_data['usd_amount']) * (70 / 100)
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, parsed_data['id'],))
                conn.commit()
            keyboard = create_keyboard1(f"https://t.me/{bot_username}?start=withdraw", summa)
            msg = (
f"<b>[🖤] Ничья в доме!\n\n"
f"<blockquote>🎲 Удача сегодня на твоей стороне, просто сделай ставку повторно</blockquote>\n\n"
f"<blockquote>💸 Деньги были возвращены с комиссией 30% <a href='https://t.me/{bot_username}?start=withdraw'>на баланс игрового бота</a></blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote></b>")
            await bot.send_photo(config.CHANNEL_ID, open("draw.jpeg", 'rb'), msg, reply_markup=keyboard)
            return msg, keyboard
        else:
            result = False
            
    
    if 'огонь' in parsed_data['comment'] or 'клевер' in parsed_data['comment'] or 'вода' in parsed_data['comment']:
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            podkrut = cursor.execute('SELECT podkrut FROM settings').fetchone()[0] 
        if podkrut == 1:
            if 'огонь' in parsed_data['comment']:
                choice = ["🔥",'🌧']
            elif 'клевер' in parsed_data['comment']:
                сhoice = ["🍀", "🌧"]
            elif 'вода' in parsed_data['comment']:
                choice = ['🍀','🌧']
            await asyncio.sleep(1)
            choices = random.choice(choice)
            dice2 = await bot.send_message(parsed_data['id'], text=choices)
            dice_value = dice2.text
            dice1 = dice_result
        else:
            choose = ['🔥', '🍀', '🌧']
            choice = random.choice(choose)
            await asyncio.sleep(1)
            dice2 = await bot.send_message(parsed_data['id'], text=choice)
            dice_value = dice2.text
            dice1 = dice_result
        await bot.forward_message(config.CHANNEL_ID, from_chat_id=us_id, message_id=dice2.message_id)
        
        if dice1 == dice_value:
            summa = float(parsed_data['usd_amount']) * (70 / 100)
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, parsed_data['id'],))
                conn.commit()
            keyboard = create_keyboard1(f"https://t.me/{bot_username}?start=withdraw", summa)
            msg = (
f"<b>[🖤] Ничья в доме!\n\n"
f"<blockquote>🎲 Удача сегодня на твоей стороне, просто сделай ставку повторно</blockquote>\n\n"
f"<blockquote>💸 Деньги были возвращены с комиссией 30% <a href='https://t.me/{bot_username}?start=withdraw'>на баланс игрового бота</a></blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote></b>")
            await bot.send_photo(config.CHANNEL_ID, open("draw.jpeg", 'rb'), msg, reply_markup=keyboard)
            return msg, keyboard
        elif dice_value in winning_values:
            result = True
        else:
            result = False



    if 'победа 1' in parsed_data['comment'] or 'п1' in parsed_data['comment'] or 'победа 2' in parsed_data['comment'] or 'п2' in parsed_data['comment'] or 'ничья' in parsed_data['comment']:
        dice1 = dice_result
        await asyncio.sleep(1)
        dice2 = await bot.send_dice(parsed_data['id'], emoji=emoji)
        dice21 = dice2.dice.value
        await bot.forward_message(config.CHANNEL_ID, from_chat_id=us_id, message_id=dice2.message_id)

        if dice1 > dice21:
            if 'победа 1' in parsed_data['comment'] or 'п1' in parsed_data['comment']:
                result = True
            else:
                result = False
        elif dice1 < dice21:
            if 'победа 2' in parsed_data['comment'] or 'п2' in parsed_data['comment']:
                result = True
            else:
                result = False
        elif dice1 == dice21:
            if 'ничья' in parsed_data['comment']:
                result = True
            else:
                summa = float(parsed_data['usd_amount']) * (70 / 100)
                with sqlite3.connect("db.db") as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, parsed_data['id'],))
                    conn.commit()
                keyboard = create_keyboard1(f"https://t.me/{bot_username}?start=withdraw", summa)
                msg = (
f"<b>[🖤] Ничья в доме!\n\n"
f"<blockquote>🎲 Удача сегодня на твоей стороне, просто сделай ставку повторно</blockquote>\n\n"
f"<blockquote>💸 Деньги были возвращены с комиссией 30% <a href='https://t.me/{bot_username}?start=withdraw'>на баланс игрового бота</a></blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote></b>")
                await bot.send_photo(config.CHANNEL_ID, open("draw.jpeg", 'rb'), msg, reply_markup=keyboard)
                return msg, keyboard
        

    if 'пвп' in parsed_data['comment']:
        dice1 = dice_result
        await asyncio.sleep(1)
        dice2 = await bot.send_dice(parsed_data['id'], emoji=emoji)
        bot_dice1 = dice2.dice.value

        player = dice1
        bot_result = bot_dice1

        await bot.forward_message(config.CHANNEL_ID, from_chat_id=us_id, message_id=dice2.message_id)

        if player > bot_result:
            result = True
        elif player < bot_result:
            result = False
        elif player == bot_result:
            summa = float(parsed_data['usd_amount']) * (70 / 100)
            with sqlite3.connect("db.db") as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, parsed_data['id'],))
                conn.commit()
            keyboard = create_keyboard1(f"https://t.me/{bot_username}?start=withdraw", summa)
            msg = (
f"<b>[🖤] Ничья в доме!\n\n"
f"<blockquote>🎲 Удача сегодня на твоей стороне, просто сделай ставку повторно</blockquote>\n\n"
f"<blockquote>💸 Деньги были возвращены с комиссией 30% <a href='https://t.me/{bot_username}?start=withdraw'>на баланс игрового бота</a></blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote></b>")
            await bot.send_photo(config.CHANNEL_ID, open("draw.jpeg", 'rb'), msg, reply_markup=keyboard)
            return msg, keyboard

    if parsed_data['comment'] in ['2б', '2м', '2 больше', '2 меньше']:
        dice1 = dice_result
        await asyncio.sleep(1)
        dice2 = await bot.send_dice(parsed_data['id'], emoji=emoji)
        dice21 = dice2.dice.value

        resultat1 = None
        resultat2 = None

        if int(dice21) in [4, 5, 6]:
            resultat1 = 'more'
        else:
            resultat1 = 'less'

        if int(dice21) in [4, 5, 6]:
            resultat2 = 'more'
        else:
            resultat2 = 'less'

        if resultat1 == 'more' and resultat2 == 'more':
            if parsed_data['comment'] in ['2б', '2 больше']:
                result = True
            else:
                result = False
        elif resultat1 == 'less' and resultat2 == 'less':
            if parsed_data['comment'] in ['2м', '2 меньше']:
                result = True
            else:
                result = False
        else:
            result = False
        await bot.forward_message(config.CHANNEL_ID, from_chat_id=us_id, message_id=dice2.message_id)

    if result:
        usd_amount = parsed_data['usd_amount']
        usd_amount = float(usd_amount)
        add_ref = usd_amount * (0.25 / 100)
        minus_cashback = usd_amount * (0.06 / 100)

        if 'плинко' in parsed_data['comment']:
            if dice_result == 4:
                winning_amount_usd = float(parsed_data['usd_amount'] * 1.4)
            elif dice_result == 5:
                winning_amount_usd = float(parsed_data['usd_amount'] * 1.6)
            elif dice_result == 6:
                winning_amount_usd = float(parsed_data['usd_amount'] * 1.9)
        else:
            winning_amount_usd = float(parsed_data['usd_amount']) * coefficient


        
        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO bets(us_id, summa, win) VALUES(?, ?, 1)", (parsed_data['id'], winning_amount_usd,))
            cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (winning_amount_usd, parsed_data['id'],))
            conn.commit()
            akuz = cursor.execute("SELECT akuz FROM users WHERE us_id=?", (parsed_data['id'],)).fetchone()[0]
            conn.commit()
            ref = cursor.execute("SELECT ref FROM users WHERE us_id=?", (parsed_data['id'],)).fetchone()[0]
            if not ref:
                pass
            else:
                if akuz == 0:
                    cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (add_ref,ref,))
                    conn.commit()
                    await bot.send_message(ref, f"<b>⚡ +15% (+{add_ref:.2f}$) от победы вашего реферала</b>")
                    winning_amount_usd = float(parsed_data['usd_amount']) * (coefficient - 0.10)

            keyboard = create_keyboard1(f"https://t.me/{bot_username}?start=withdraw", winning_amount_usd)
            result_message = (
                f"<b>[🤍] Победа в доме!</b>\n\n"
                f"<blockquote><b>💸 CaseDeWin поздравляет с выигрышем {winning_amount_usd:.2f}$!</b></blockquote>\n\n"
                f"<b><i><u><a href='https://t.me/{bot_username}?start=withdraw'>Выигрыш уже зачислен на ваш баланс в игровом боте</a></u></i></b>\n\n"
                f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote>"
            )
    else:
        usd_amount = parsed_data['usd_amount']
        usd_amount = float(usd_amount)
        add_cashback = usd_amount * (6 / 100)
        add_ref = usd_amount * (15 / 100)

        with sqlite3.connect("db.db") as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO bets(us_id,summa,lose) VALUES(?,?,1)", (parsed_data['id'],usd_amount,))
            cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (add_cashback,parsed_data['id'],))
            conn.commit()
            if usd_amount > 5:
                text = f"<blockquote><b>Вам начислен кэшбек в размере {add_cashback:.1f}$ на ваш кэшбек-счет в @{bot_username}</b></blockquote>\n\n"
            else: 
                text = ""

        keyboard = create_keyboard1()
        result_message = (
            f"<b>[💔] Проигрыш в доме!</b>\n\n"
            f"<blockquote><i><b>{random_quote()}</b></i></blockquote>\n\n"
            f"{text}"
            f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote>"
        )

    return result_message, keyboard




async def handle_bet(parsed_data, bet_type, us_id, msg_id, processed_lines, line):
    try:
        if processed_lines or line is not None:
            processed_lines.append(line)
        emoji, winning_values = DICE_CONFIG[bet_type]
        if emoji and winning_values or emoji or winning_values:
            if 'камень' in parsed_data['comment'] or 'ножницы' in parsed_data['comment'] or 'бумага' in parsed_data['comment']:
                dice_message = await bot.send_message(config.CHANNEL_ID, text=emoji)
                dice_result = dice_message.text
                result = None
                result_message, keyboard = await send_result_message(result, parsed_data, dice_result, COEFFICIENTS[bet_type], us_id, msg_id)
            elif 'победа 1' in parsed_data['comment'] or 'п1' in parsed_data['comment'] or 'победа 2' in parsed_data['comment'] or 'п2' in parsed_data['comment'] or 'ничья' in parsed_data['comment']:
                dice1 = await bot.send_dice(config.CHANNEL_ID, emoji=emoji)
                dice_result = dice1.dice.value
                result = None
                result_message, keyboard = await send_result_message(result, parsed_data, dice_result, COEFFICIENTS[bet_type], us_id, msg_id)
            elif 'пвп' in parsed_data['comment']:
                dice1 = await bot.send_dice(config.CHANNEL_ID, emoji=emoji)
                dice_result = dice1.dice.value
                result = None
                result_message, keyboard = await send_result_message(result, parsed_data, dice_result, COEFFICIENTS[bet_type], us_id, msg_id)
            elif parsed_data['comment'] in ['2б', '2м', '2 больше', '2 меньше']:
                dice1 = await bot.send_dice(config.CHANNEL_ID, emoji=emoji)
                dice_result = dice1.dice.value
                result = None
                result_message, keyboard = await send_result_message(result, parsed_data, dice_result, COEFFICIENTS[bet_type], us_id, msg_id)
            elif 'огонь' in parsed_data['comment'] or 'клевер' in parsed_data['comment'] or 'вода' in parsed_data['comment']:
                dice_message = await bot.send_message(config.CHANNEL_ID, text=emoji)
                dice_result = dice_message.text
                result = None
                result_message, keyboard = await send_result_message(result, parsed_data, dice_result, COEFFICIENTS[bet_type], us_id, msg_id)
            elif 'орел' in parsed_data['comment'] or 'решка' in parsed_data['comment']:  
                coins = ['orel.tgs', 'reuka.tgs']
                choice = random.choice(coins)
                await bot.send_sticker(config.CHANNEL_ID, sticker=open(choice, 'rb'))
                dice_result = choice
                result = dice_result in winning_values
                result_message, keyboard = await send_result_message(result, parsed_data, dice_result, COEFFICIENTS[bet_type], us_id, msg_id)
            else:
                dice_result = await podkrut_system(parsed_data, bet_type)
                result = dice_result in winning_values
                result_message, keyboard = await send_result_message(result, parsed_data, dice_result, COEFFICIENTS[bet_type], us_id, msg_id)
            image = config.LOSE_IMAGE if '[💔] Проигрыш в доме!' in result_message else config.WIN_IMAGE
            if "[🖤] Ничья в доме!" not in result_message:
                await bot.send_photo(config.CHANNEL_ID, open(image, 'rb'), result_message, reply_markup=keyboard)
        else:
            amount = float(parsed_data['usd_amount'])
            summa = amount * (10 / 100)
            cb_balance = get_cb_balance()
            user_id = parsed_data['id']
            if float(cb_balance) >= float(summa) and float(summa) >= 0.02:
                check = await create_check(summa, user_id)
                await bot.send_message(config.CHANNEL_ID, f"<b>[❌] Ошибка!\n\n{parsed_data['name']} - Вы неправильно указали комментарий к депозиту.\n<blockquote>Был совершен возврат денежных средств с комиссией 10%.</blockquote>", reply_markup=create_keyboard(check, summa))
            else:
                await bot.send_message(config.CHANNEL_ID,
                                   f"<b>[❌] Ошибка!\n\n{parsed_data['name']} - Вы</b> неправильно указали комментарий к депозиту.\nЗаберите ваши деньги у администратора",
                                   reply_markup=create_keyboard())
    except Exception as e:
        await bot.send_message(config.LOGS_ID, f"<blockquote><b>❌ Ошибка при обработке ставки: <code>{str(e)}</code></b></blockquote>")



queue_file = 'bet_queue.txt'
processing_lock = asyncio.Lock()

async def send_text_name(message: types.Message):
    await bot.send_message(config.CHANNEL_ID, f"""<b>[🎰] Играй и зарабатывай с {config.USERNAME_LINK}.

Добавь приписку {config.USERNAME_LINK} и получай дополнительный бонус за активность! С каждой ставкой с припиской тебе будет добавляться специальный коэффициент, который увеличивает твой приз! 🚀

Обязательно условие в описание профиля поставить следующий текст:</b>

<blockquote><b>В {config.USERNAME_LINK} каждый ход — шанс удвоить свой выигрыш! [🎰]. Коэф — x2</b></blockquote>""")

# Диапозон: 1.5

async def podkrut_system_bot(parsed_data, bet_type, message):
    emoji, winning_values = DICE_CONFIG[bet_type]
    amount = float(parsed_data['usd_amount'])
    bot_info = await bot.get_me()
    bot_id = bot_info.id

    
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT scum, podkrut, range FROM settings")
        scum, podkrut_enabled, max_attempts = cursor.fetchone()


    if parsed_data['comment'] in ['победа1', 'победа2', 'ничья'] or podkrut_enabled != 1 or scum >= amount:
        dice_message = await bot.send_dice(parsed_data['id'], emoji) if emoji else await bot.send_dice(parsed_data['id'])
        return dice_message.dice.value

    
    attempt = 0
    while attempt < max_attempts:
        dice_message = await bot.send_dice(parsed_data['id'], emoji) if emoji else await bot.send_dice(parsed_data['id'])
        dice_result = dice_message.dice.value

        if dice_result not in winning_values:
            time = datetime.now().strftime("%H:%M")
            if attempt == 0:
                print(f"[CASINO]: {time} - АВТО-LOSE")
            else:
                print(f"[PODKRUT]: {time} - Подкрут завершен после {attempt} попыток")
            return dice_result, dice_message.message_id

        
        #await bot.delete_message(message.chat.id, dice_message.message_id)
        attempt += 1


async def podkrut_system(parsed_data, bet_type):
    emoji, winning_values = DICE_CONFIG[bet_type]
    amount = float(parsed_data['usd_amount'])

    
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT scum, podkrut, range FROM settings")
        scum, podkrut_enabled, max_attempts = cursor.fetchone()


    if parsed_data['comment'] in ['победа1', 'победа2', 'ничья'] or podkrut_enabled != 1 or scum >= amount:
        dice_message = await bot.send_dice(config.CHANNEL_ID, emoji) if emoji else await bot.send_dice(config.CHANNEL_ID)
        return dice_message.dice.value

    
    attempt = 0
    while attempt < max_attempts:
        dice_message = await bot.send_dice(config.CHANNEL_ID, emoji) if emoji else await bot.send_dice(config.CHANNEL_ID)
        dice_result = dice_message.dice.value

        if dice_result not in winning_values:
            time = datetime.now().strftime("%H:%M")
            if attempt == 0:
                print(f"[CASINO]: {time} - АВТО-LOSE")
            else:
                print(f"[PODKRUT]: {time} - Подкрут завершен после {attempt} попыток")
            return dice_result

        
        await bot.delete_message(config.CHANNEL_ID, dice_message.message_id)
        attempt += 1



def get_nicks():
    ass = []
    with open('nicks.txt', 'r', encoding='utf-8') as nick:
        for i in nick.read().split('\n'):
            stripped_line = i.strip()
            if stripped_line: 
                ass.append(stripped_line)
    return ass
   


NICKS = get_nicks()

async def send_bet_message(game_comment, game_emoji):
    bot_username = await bot.get_me()
    bot_username = bot_username.username
    random_bet = random.uniform(1, 5)
    player_link = f"""<a href="https://t.me/{bot_username}?start=user{random.randint(100000000, 999999999)}">{random.choice(NICKS)}</a>"""
    bet_msg = await bot.send_message(config.CHANNEL_ID, f"""<b>[🏛️] Дом победы принял ставку!

<blockquote>[🤵] Игрок - {random.choice(NICKS)}</blockquote>
<blockquote>[{game_emoji}] Ставит на {game_comment}</blockquote>
<blockquote>[💵] Сумма ставки - {random_bet:.2f} $</blockquote></b>""")
    return random_bet, bet_msg.message_id



async def send_result_message_fake(result, game_comment, summ, dice_result, coefficient, emoji, betid):
    bot_username = await bot.get_me()
    bot_username = bot_username.username
    dice2 = None
    duel1 = None
    emoji, winning_values = DICE_CONFIG[game_comment]


    if 'огонь' in game_comment or 'клевер' in game_comment or 'вода' in game_comment:
        choose = ['🔥', '🍀', '🌧']
        choice = random.choice(choose)
        await asyncio.sleep(1)
        msg_dice = await bot.send_message(config.CHANNEL_ID, text=choice)
        dice_value = msg_dice.text
        if dice_result == dice_value:
            summa = float(summ) * (70 / 100)
            keyboard = create_keyboard(f"https://t.me/{bot_username}?start=withdraw", summa)
            msg = (
f"<b>[🖤] Ничья в доме!\n\n"
f"<blockquote>🎲 Удача сегодня на твоей стороне, просто сделай ставку повторно</blockquote>\n\n"
f"<blockquote>💸 Деньги были возвращены с комиссией 30%</blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote></b>")
            await bot.send_photo(config.CHANNEL_ID, open("draw.jpeg", 'rb'), msg, reply_markup=keyboard)
            return
        elif dice_value in winning_values:
            result = True
        else:
            result = False

    if 'камень' in game_comment or 'ножницы' in game_comment or 'бумага' in game_comment:
        choose = ['✋', '👊', '✌️']
        choice = random.choice(choose)
        await asyncio.sleep(1)
        msg_dice = await bot.send_message(config.CHANNEL_ID, text=choice)
        dice_value = msg_dice.text
        if dice_result == dice_value:
            summa = float(summ) * (70 / 100)
            keyboard = create_keyboard(f"https://t.me/{bot_username}?start=withdraw", summa)
            msg = (
f"<b>[🖤] Ничья в доме!\n\n"
f"<blockquote>🎲 Удача сегодня на твоей стороне, просто сделай ставку повторно</blockquote>\n\n"
f"<blockquote>💸 Деньги были возвращены с комиссией 30%</blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote></b>")
            await bot.send_photo(config.CHANNEL_ID, open("draw.jpeg", 'rb'), msg, reply_markup=keyboard)
            return
        elif dice_value in winning_values:
            result = True
        else:
            result = False

    if 'победа 1' in game_comment or 'п1' in game_comment or 'победа 2' in game_comment or 'п2' in game_comment or 'ничья' in game_comment:
        dice1 = dice_result
        await asyncio.sleep(1)
        dice2 = await bot.send_dice(config.CHANNEL_ID, emoji=emoji)
        dice2 = dice2.dice.value

        if dice1 > dice2:
            if 'победа 1' in game_comment or 'п1' in game_comment:
                result = True
            else:
                result = False
            duel1 = 'первого'
        elif dice1 < dice2:
            if 'победа 2' in game_comment or 'п2' in game_comment:
                result = True
            else:
                result = False
            duel1 = 'второго'
        elif dice1 == dice2:
            if 'ничья' in game_comment:
                result = True
            else:
                result = False
            duel = 3

    if 'пвп' in game_comment:
        dice1 = dice_result
        await asyncio.sleep(1)
        bot_dice1 = await bot.send_dice(config.CHANNEL_ID, emoji=emoji)
        bot_dice1 = bot_dice1.dice.value

        player = dice1
        bot_result = bot_dice1

        if player > bot_result:
            result = True
        elif player < bot_result:
            result = False
        elif player == bot_result:
            result = False
            
            

    if game_comment in ['2б', '2м', '2 больше', '2 меньше']:
        dice1 = dice_result
        await asyncio.sleep(1)
        dice2 = await bot.send_dice(config.CHANNEL_ID, emoji=emoji)
        dice2 = dice2.dice.value

        resultat1 = None
        resultat2 = None

        if int(dice1) in [4, 5, 6]:
            resultat1 = 'more'
        else:
            resultat1 = 'less'

        if int(dice2) in [4, 5, 6]:
            resultat2 = 'more'
        else:
            resultat2 = 'less'

        if resultat1 == 'more' and resultat2 == 'more':
            if game_comment in ['2б', '2 больше']:
                result = True
            else:
                result = False
        elif resultat1 == 'less' and resultat2 == 'less':
            if game_comment in ['2м', '2 меньше']:
                result = True
            else:
                result = False
        else:
            result = False

    winning_amount_usd = float(summ) * coefficient 
    if result:
        markup = create_keyboard(f"https://t.me/{bot_username}?start=withdraw", winning_amount_usd)
        result_message = (
 f"<b>[🤍] Победа в доме!</b>\n\n"
 f"<blockquote><b>💸 CaseDeWin поздравляет с выигрышем  {winning_amount_usd:.2f}$!</b></blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote>"
            )
    else:
        markup = create_keyboard()
        add_cashback = summ * (6 / 100)
        result_message = (
"<b>[💔] Проигрыш в доме!</b>\n\n"
f"<blockquote><i><b>{random_quote()}</b></i></blockquote>\n\n"
f"<blockquote><b>Вам начислен кэшбек в размере {add_cashback:.1f}$ на ваш кэшбек-счет в @{bot_username}</b></blockquote>\n\n"
f"<blockquote><b><a href='https://t.me/{bot_username}'>Реферальный бот</a> • <a href='{config.NEWS_LINK}'>Новостной</a> • <a href='{config.OWNER_LINK}'>Поддержка</a> • <a href='{config.PEREHOD_LINK}'>Переходник</a></b></blockquote>"
)
    image = config.LOSE_IMAGE if '[💔] Проигрыш в доме!' in result_message else config.WIN_IMAGE
    await bot.send_photo(config.CHANNEL_ID, open(image, 'rb'), result_message, reply_markup=markup)
    sleep = 22
    await asyncio.sleep(sleep)


async def fake():
    while True:
        TEXT_GAMES = {'камень', 'ножницы', 'бумага', 'клевер', 'огонь', 'вода'}
        with sqlite3.connect("db.db", isolation_level=None, timeout=10) as conn:
            conn.execute("BEGIN IMMEDIATE")  
            cursor = conn.cursor()
            cursor.execute("SELECT fake FROM settings LIMIT 1")
            row = cursor.fetchone()


        for game_name, (emoji, winning_values) in DICE_CONFIG.items():
            if row and row[0] == 0:
                return
            bet, bet_id = await asyncio.wait_for(send_bet_message(game_name, emoji), timeout=10.0)

            if game_name in TEXT_GAMES:
                dice_message = await asyncio.wait_for(bot.send_message(config.CHANNEL_ID, text=emoji), timeout=10.0)
                dice_result = dice_message.text
            else:
                dice_message = await asyncio.wait_for(bot.send_dice(config.CHANNEL_ID, emoji=emoji), timeout=10.0)
                dice_result = dice_message.dice.value

            is_win = dice_result in winning_values
            await send_result_message_fake(is_win, game_name, bet, dice_result, COEFFICIENTS[game_name], emoji, bet_id)

        await asyncio.sleep(1)


async def add_bet_to_queue(user_id, username, amount, comment, msg_id):
    with open(queue_file, 'a', encoding='utf-8') as file:
        file.write(f"{user_id}‎ {username}‎ {amount}‎ {comment}‎ {msg_id}\n")



#@dp.channel_post_handler()
async def fuck_oplata(message: types.Message):
    if message.chat.id == config.BET_ID:
        if message.entities:
            if message.entities[0].user:
                user = message.entities[0].user
                name = user.full_name
                msg_text = message.text.removeprefix(name).replace("🪙", "")
                user_id = int(user.id)
                amount = float(msg_text.split("отправил(а)")[1].split()[0].replace(',', ""))
                with sqlite3.connect('db.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (amount, user_id,))
                    conn.commit()
                keyboard = InlineKeyboardMarkup()
                keyboard.add(InlineKeyboardButton("Сделать ставку", url='https://t.me/CasaDeWin_Bot?start=game'))
                await bot.send_message(user_id, f'<b>💰 Баланс на сумму <code>{amount:.2f}$</code> успешно пополнен.\n<blockquote>CasaDeWin приветствует тебя в игре! Ставка — твой следующий шаг.</blockquote></b>',reply_markup=keyboard)







@dp.channel_post_handler()
async def check_messages(message: types.Message):
    try:
        if message.chat.id == config.LOGS_ID:
            if not 'tg://user?id=' in message.md_text:
                player_name = message.text.split("отправил(а)")[0].strip()
                await bot.send_message(config.CHANNEL_ID, f"""<b>[⛔️] Ошибка!
{player_name} - y вас закрыта пересылка сообщений в настройках telegram, 
обратитесь в тех. поддержку за возвратом средств.</b>""", reply_markup=ts())
            
            if 'отправил(а)' in message.text:
                try:
                    async with processing_lock:
                        parsed_data = parse_message(message)

                        try:
                            with sqlite3.connect("db.db") as conn:
                                cursor = conn.cursor()
                                exist = cursor.execute("SELECT * FROM users WHERE us_id=?", (parsed_data['id'],)).fetchone()
                                if not exist:
                                    cursor.execute("INSERT OR IGNORE INTO users(us_id) VALUES(?)", (parsed_data['id'],))
                                    conn.commit()

                            with sqlite3.connect("db.db") as conn:
                                cursor = conn.cursor()
                                cursor.execute("INSERT INTO deposits(us_id,summa) VALUES(?,?)", (parsed_data['id'],parsed_data['usd_amount'],))
                                conn.commit()
                        except:
                            pass

                        name = parsed_data['name']
                        if "*" in name:
                            name = name.split("*")[0]

                        if '💬' in message.text:
                            await add_bet_to_queue(parsed_data['id'], name, parsed_data['usd_amount'], parsed_data['comment'], message.message_id)
                            await asyncio.sleep(8)
                        else:
                            await add_bet_to_queue(parsed_data['id'], name, parsed_data['usd_amount'], '', message.message_id)
                            await asyncio.sleep(8)

                        if os.path.exists(queue_file):
                            with open(queue_file, 'r', encoding='utf-8') as file:
                                lines = file.readlines()

                            processed_lines = []
                            for line in lines:
                                with sqlite3.connect("db.db") as conn:
                                    cursor = conn.cursor()
                                    status = cursor.execute("SELECT stop FROM settings").fetchone()[0]

                                if int(status) == 1:
                                    return

                                parts = line.strip().split('‎ ')
                                if len(parts) != 5:
                                    continue

                                user_id, username, amount, comment_lower, msg_id = parts

                                if user_id.isdigit():
                                    amount = float(amount)
                                    amount = f"{amount:.2f}"
                                    amount = float(amount)
                                    if not comment_lower or not comment_lower.strip() or comment_lower == '':
                                        summa = float(parsed_data['usd_amount']) * (87 / 100)
                                        with sqlite3.connect("db.db") as conn:
                                            cursor = conn.cursor()
                                            cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, parsed_data['id'],))
                                            conn.commit()
                                        bot_username = await bot.get_me()
                                        bot_username = bot_username.username
                                        await bot.send_message(config.CHANNEL_ID, f"""<b>[⛔️] Ошибка!

{parsed_data['name']} - Вы забыли написать <a href='{config.RULES_LINK}'>комментарий к игре.</a>
Был совершён возврат денежных средств <a href="https://t.me/{bot_username}?start=withdraw">на баланс бота</a>
<blockquote><code>Комиссия составляет: 7%.</code></blockquote></b>""", disable_web_page_preview=True)
                                    
                                    with sqlite3.connect("db.db") as conn:
                                        cursor = conn.cursor()
                                        max_summ = cursor.execute("SELECT max_amount FROM settings").fetchone()[0]

                                    if float(max_summ) < float(amount):
                                        summa = float(parsed_data['usd_amount']) * (90 / 100)

                                        with sqlite3.connect("db.db") as conn:
                                            cursor = conn.cursor()
                                            cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, parsed_data['id'],))
                                            conn.commit()
                                        await bot.send_message(config.CHANNEL_ID, f"<b>❌ Пользователь {parsed_data['name']} оплатил счёт c превышением максимальной суммы, сумма <code>{summa:.2f}$</code> Комиссия <code>10%!</code></b>", reply_markup=None)
                                    else:
                                        count = 0

                                        for bet_type in DICE_CONFIG.keys():
                                            if bet_type == parsed_data['comment']:
                                                count += 1
                                                break

                                        if count == 0:
                                            summa = float(parsed_data['usd_amount']) * (93 / 100)
                                            with sqlite3.connect("db.db") as conn:
                                                cursor = conn.cursor()
                                                cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (summa, parsed_data['id'],))
                                                conn.commit()
                                            bot_username = await bot.get_me()
                                            bot_username = bot_username.username
                                            await bot.send_message(config.CHANNEL_ID, f"""<b>[⛔️] Ошибка!

{parsed_data['name']} - Вы написали неверный <a href='{config.RULES_LINK}'>комментарий к игре.</a>
Был совершён возврат денежных средств <a href="https://t.me/{bot_username}?start=withdraw">на баланс бота</a>
<blockquote><code>Комиссия составляет: 7%.</code></blockquote></b>""", disable_web_page_preview=True)
                                        else:
                                            status = cursor.execute("SELECT ex FROM settings").fetchone()[0]

                                            if status == 1:
                                                add_text = " ( Сумма умножена на 1.1! )"
                                            else:
                                                add_text = ""

                                            if status == 1:
                                                add_text2 = "<b>[🎉] Акция: каждая ставка умножается на 1.1x! Успейте воспользоваться выгодой!</b>"
                                            else:
                                                add_text2 = ""

                                            game_emoji = DICE_CONFIG[parsed_data['comment']][0]
                                            bet_msg = await bot.send_message(config.CHANNEL_ID, f"""<b>[🏛️] Дом победы принял ставку!

<blockquote>[🤵] Игрок - {parsed_data['name']}</blockquote>
<blockquote>[{game_emoji}] Ставит на {parsed_data['comment']}</blockquote>
<blockquote>[💵] Сумма ставки - {parsed_data['usd_amount']:.2f} $</blockquote></b>""")

                                            for bet_type in DICE_CONFIG.keys():
                                                if bet_type == parsed_data['comment']:
                                                    await handle_bet(parsed_data, bet_type, bet_msg.message_id, msg_id, processed_lines, line)
                                                    break
                                else:
                                    pass
                                processed_lines.append(line)
                                await asyncio.sleep(1)
                            
                            with open(queue_file, 'w', encoding='utf-8') as file:
                                for line in lines:
                                    if line not in processed_lines:
                                        file.write(line)
                                return
                except Exception as e:
                    await bot.send_message(config.LOGS_ID, f"<blockquote><b>❌ Ошибка при обработке сообщения: <code>{str(e)}</code></b></blockquote>")
        
        if message.chat.id == config.BET_ID:
            if message.entities:
                if message.entities[0].user:
                    user = message.entities[0].user
                    name = user.full_name
                    msg_text = message.text.removeprefix(name).replace("🪙", "")
                    user_id = int(user.id)
                    amount = float(msg_text.split("отправил(а)")[1].split()[0].replace(',', ""))
                    with sqlite3.connect('db.db') as conn:
                        cursor = conn.cursor()
                        cursor.execute("UPDATE users SET balance=balance+? WHERE us_id=?", (amount, user_id,))
                        conn.commit()
                    keyboard = InlineKeyboardMarkup()
                    keyboard.add(InlineKeyboardButton("Сделать ставку", url='https://t.me/CasaDeWin_Bot?start=game'))
                    await bot.send_message(user_id, f'<b>💰 Баланс на сумму <code>{amount:.2f}$</code> успешно пополнен.\n<blockquote>CasaDeWin приветствует тебя в игре! Ставка — твой следующий шаг.</blockquote></b>',reply_markup=keyboard)
    
    except Exception as e:
        await bot.send_message(config.LOGS_ID, f"<blockquote><b>❌ Ошибка при обработке сообщения: <code>{str(e)}</code></b></blockquote>")

async def contestss(amount, username):
    contests = get_all_contests()
    if contests:
        for contest in contests:
            if amount > float(contest[3]):
                if amount > float(contest[3]) and username != contest[4] or username !=contest[6]:
                    pass
                else:
                    return
                if contest[2] is not None:
                    update_contest(contest[2], contest[0], top2=True, top2_summa=contest[3])
                if contest[4] is not None:
                    update_contest(contest[4], contest[0], top3=True, top3_summa=contest[5])
                if contest[2] is not None and contest[2] == username:
                    update_contest('Пустое место', contest[0], top1=True, top1_summa=0.0)
                if contest[4] is not None and contest[4] == username:
                    update_contest('Пустое место', contest[0], top2=True, top2_summa=0.0)
                if contest[6] is not None and contest[6] == username:
                    update_contest('Пустое место', contest[0], top3=True, top3_summa=0.0)
                update_contest(username, contest[0], top1=True, top1_summa=amount)
            elif amount > float(contest[5]):
                if amount > float(contest[5]) and username !=contest[2] or username != contest[6]:
                    pass
                else:
                    return
                if contest[4] is not None:
                    update_contest(contest[4], contest[0], top3=True, top3_summa=contest[5])
                if contest[2] is not None and contest[2] == username:
                    update_contest('Пустое место', contest[0], top1=True, top1_summa=0.0)
                if contest[4] is not None and contest[4] == username:
                    update_contest('Пустое место', contest[0], top2=True, top2_summa=0.0)
                if contest[6] is not None and contest[6] == username:
                    update_contest('Пустое место', contest[0], top3=True, top3_summa=0.0)
                update_contest(username, contest[0], top2=True, top2_summa=amount)
            elif amount > float(contest[7]):
                if amount > float(contest[7]) and username != contest[2] or username != contest[4]:
                    pass
                else:
                    return
                if contest[2] is not None and contest[2] == username:
                    update_contest('Пустое место', contest[0], top1=True, top1_summa=0.0)
                if contest[4] is not None and contest[4] == username:
                    update_contest('Пустое место', contest[0], top2=True, top2_summa=0.0)
                if contest[6] is not None and contest[6] == username:
                    update_contest('Пустое место', contest[0], top3=True, top3_summa=0.0)
                update_contest(username, contest[0], top3=True, top3_summa=amount)

async def check_contest():
    with sqlite3.connect('db.db') as conn:
        cursor = conn.cursor()
        contests = cursor.execute("SELECT * FROM contests WHERE end=0").fetchall()
    if contests:
        for contest in contests:
            contest_end_str = contest[8]
            contest_end = datetime.strptime(contest_end_str, "%Y-%m-%d %H:%M:%S")
            current_datetime = datetime.now()
            if current_datetime == contest_end:
                await bot.send_message(config.CHANNEL_ID, f"<blockquote>🎁 КОНКУРС ЗАВЕРШЁН!</blockquote>\n\n👤 Победитель: <code>{contest[2]}</code>\n💸 Его ставка: <code>{contest[3]:.2f}$</code>\n\n<blockquote>🧑‍💻 Заберите свой приз у администрации: {config.OWNER_LINK}\n\n🎰 Приятных игр от {config.CASINO_NAME}!</blockquote>", reply_to_message_id=contest[10])
                with sqlite3.connect("db.db") as conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE contests SET end=1 WHERE id=?", (contest[0],))
                    conn.commit()


if __name__ == '__main__':
    with sqlite3.connect("db.db") as conn:
        cursor = conn.cursor()
        cursor.execute("""CREATE TABLE IF NOT EXISTS users(
        us_id INT UNIQUE,
        join_date DATETIME DEFAULT CURRENT_TIMESTAMP,
        username TEXT,
        ref INT,
        ref_balance REAL DEFAULT 0.0,
        cashback REAL DEFAULT 0.0,
        ref_total REAL DEFAULT 0.0,
        balance INT DEFAULT 0,
        akuz INT DEFAULT 0,
        zarabotor REAL DEFAULT 0.0,
        akuz_total INT DEFAULT 0
);""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS deposits(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        summa INT,
        us_id INT
);""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS bets(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        summa REAL,
        win INT DEFAULT 0,
        lose INT DEFAULT 0,
        us_id INT
);""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS settings(
        invoice_link TEXT PRIMARY KEY,
        max_amount DEFAULT 25,
        podkrut INT DEFAULT 0,
        stop INT DEFAULT 0,
        ex INT DEFAULT 0,
        scum INT DEFAULT 0,
        range INT DEFAULT 10,
        summa INT DEFAULT 5,
        fake INT DEFAULT 0,
        fake1 INT DEFAULT 0
                       
);""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS contests(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        summa INT,
        top1 TEXT,
        top1_summa INT DEFAULT 0,
        top2 TEXT,
        top2_summa INT DEFAULT 0,
        top3 TEXT,
        top3_summa INT DEFAULT 0,
        end_date DATETIME,
        end INT DEFAULT 0,
        msg_id INT
);""")
        cursor.execute("""CREATE TABLE IF NOT EXISTS queue(
        us_id INT,
        summa INT,
        data REAL,
        text TEXT
);""")
        conn.commit()
        cursor.execute(f"INSERT OR IGNORE INTO settings(invoice_link) VALUES('{config.BET_URL}')")
        conn.commit()
    loop = asyncio.get_event_loop()
    loop.create_task(fake())
    executor.start_polling(dp, skip_updates=True)
