# ♠️ BLACK ACE CASINO - без Replit, без Secrets

import asyncio, logging, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo, LabeledPrice, PreCheckoutQuery

# --- ВСТАВЬ СЮДА СВОИ ДАННЫЕ ---
TOKEN = "9169172553:AAGj2eAvkkmbUFaM_JrlebT9LIpXP-aWqu4"
WEBAPP_URL = "https://samo-um.github.io/Black-Ace-/"
# ------------------------------

bot = Bot(token=TOKEN)
dp = Dispatcher()
balances = {}
users = {}

PACKS = {
    "pack_50": {"stars": 50, "chips": 500, "title": "500 фишек"},
    "pack_100": {"stars": 100, "chips": 1200, "title": "1 200 фишек +20%"},
    "pack_250": {"stars": 250, "chips": 3500, "title": "3 500 фишек +40%"},
    "pack_500": {"stars": 500, "chips": 8000, "title": "8 000 фишек +60%"},
    "pack_1000": {"stars": 1000, "chips": 20000, "title": "20 000 фишек x2"},
    "pack_2500": {"stars": 2500, "chips": 60000, "title": "60 000 фишек x2.4"},
}

def get_bal(uid): return balances.get(uid, 100)
def add_bal(uid, a):
    balances[uid] = get_bal(uid) + a
    return balances[uid]

def main_kb(uid):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎰 ИГРАТЬ В СЛОТ", web_app=WebAppInfo(url=WEBAPP_URL))],
        [InlineKeyboardButton(text=f"⭐ Баланс: {get_bal(uid)} фишек", callback_data="bal")],
        [InlineKeyboardButton(text="💳 ПОПОЛНИТЬ ЗА ЗВЁЗДЫ", callback_data="topup")],
        [InlineKeyboardButton(text="🎁 Бонус", callback_data="bonus"), InlineKeyboardButton(text="👑 VIP", callback_data="vip")],
        [InlineKeyboardButton(text="🏆 Топ игроков", callback_data="top"), InlineKeyboardButton(text="📜 Правила", callback_data="rules")],
    ])

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"BLACK ACE ALIVE")
    def log_message(self, *a): pass
def alive():
    try:
        s = HTTPServer(('0.0.0.0', 8080), H)
        threading.Thread(target=s.serve_forever, daemon=True).start()
    except: pass

@dp.message(CommandStart())
async def start(m: types.Message):
    uid = m.from_user.id
    users[uid] = {"name": m.from_user.first_name}
    if uid not in balances: balances[uid] = 100
    await m.answer(f"♠️ <b>BLACK ACE CASINO</b>\nSINCE 1976 • MACAU\n\n👋 Привет, {m.from_user.first_name}!\n💰 Баланс: <b>{get_bal(uid)} фишек</b>\n\n🎰 Слоты | 🎡 Рулетка | 🎱 Бильярд\n💳 Пополнение только за ⭐ Telegram Stars\n\nЖми ИГРАТЬ 👇", parse_mode="HTML", reply_markup=main_kb(uid))

@dp.callback_query(F.data=="back")
async def back(c: types.CallbackQuery):
    await c.message.edit_text(f"♠️ <b>BLACK ACE CASINO</b>\n\n💰 Баланс: <b>{get_bal(c.from_user.id)} фишек</b>", parse_mode="HTML", reply_markup=main_kb(c.from_user.id))
    await c.answer()

@dp.callback_query(F.data=="bal")
async def bal_cb(c: types.CallbackQuery):
    await c.message.answer(f"⭐ Баланс: <b>{get_bal(c.from_user.id)} фишек</b>", parse_mode="HTML")
    await c.answer()

@dp.callback_query(F.data=="topup")
async def topup(c: types.CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⭐ 50 Stars → 500 фишек", callback_data="buy_pack_50")],
        [InlineKeyboardButton(text="⭐ 100 Stars → 1 200 фишек 🔥", callback_data="buy_pack_100")],
        [InlineKeyboardButton(text="⭐ 250 Stars → 3 500 фишек 🔥", callback_data="buy_pack_250")],
        [InlineKeyboardButton(text="⭐ 500 Stars → 8 000 фишек 👑", callback_data="buy_pack_500")],
        [InlineKeyboardButton(text="⭐ 1000 Stars → 20 000 фишек 👑", callback_data="buy_pack_1000")],
        [InlineKeyboardButton(text="⭐ 2500 Stars → 60 000 фишек 💎", callback_data="buy_pack_2500")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back")],
    ])
    await c.message.edit_text("💳 <b>ПОПОЛНЕНИЕ</b>\n\n<b>Сколько вы хотите пополнить?</b>\n\nОплата реальными ⭐ Telegram Stars.\nФишки приходят мгновенно.", parse_mode="HTML", reply_markup=kb)
    await c.answer()

@dp.callback_query(F.data.startswith("buy_"))
async def buy(c: types.CallbackQuery):
    pack = PACKS[c.data.replace("buy_", "")]
    await bot.send_invoice(chat_id=c.from_user.id, title=f"Black Ace - {pack['title']}", description=f"Покупка {pack['chips']} фишек за {pack['stars']} ⭐", payload=c.data.replace("buy_", ""), currency="XTR", prices=[LabeledPrice(label=pack['title'], amount=pack['stars'])], provider_token="")
    await c.answer()

@dp.pre_checkout_query()
async def pre(q: PreCheckoutQuery): await q.answer(ok=True)

@dp.message(F.successful_payment)
async def success(m: types.Message):
    pack = PACKS[m.successful_payment.invoice_payload]
    new_bal = add_bal(m.from_user.id, pack['chips'])
    await m.answer(f"✅ Оплата прошла!\n\n⭐ Оплатил: {pack['stars']} Stars\n💰 +{pack['chips']} фишек\n💳 Баланс: {new_bal} фишек", parse_mode="HTML")

@dp.callback_query(F.data=="bonus")
async def bonus_cb(c: types.CallbackQuery):
    await c.message.answer("🎁 Бонус новичка 100 фишек уже выдан при старте!", parse_mode="HTML"); await c.answer()
@dp.callback_query(F.data=="vip")
async def vip_cb(c: types.CallbackQuery):
    await c.message.answer("👑 VIP скоро откроется!", parse_mode="HTML"); await c.answer()
@dp.callback_query(F.data=="top")
async def top_cb(c: types.CallbackQuery):
    s = sorted(balances.items(), key=lambda x: x[1], reverse=True)[:10]
    t = "🏆 ТОП ИГРОКОВ\n\n" + "\n".join([f"{i}. {users.get(u, {}).get('name','Игрок')} — {b} фишек" for i,(u,b) in enumerate(s,1)])
    await c.message.answer(t, parse_mode="HTML"); await c.answer()
@dp.callback_query(F.data=="rules")
async def rules_cb(c: types.CallbackQuery):
    await c.message.answer("📜 Правила: Игра на фишки. Пополнение только за ⭐ Stars. 18+", parse_mode="HTML"); await c.answer()

async def main():
    alive(); logging.basicConfig(level=logging.INFO); print("BLACK ACE ЗАПУЩЕН")
    await dp.start_polling(bot)
if __name__=="__main__": asyncio.run(main())
