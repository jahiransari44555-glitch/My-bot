import os
import json
import time
import asyncio
import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    PreCheckoutQueryHandler,
    ContextTypes,
    filters
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
CHANNEL_ID = os.environ.get("CHANNEL_ID")
CHANNEL_LINK = os.environ.get("CHANNEL_LINK")
PREMIUM_CHANNEL_ID = os.environ.get(
    "PREMIUM_CHANNEL_ID"
)
PREMIUM_LINK = os.environ.get(
    "PREMIUM_LINK",
    "https://t.me/+example"
)
UPI_ID = os.environ.get("UPI_ID", "test@upi")
PRICE = 99
DAYS = 30

USERS_FILE = "users.json"
ADMINS = set()
ADMINS.add(ADMIN_ID)

def load_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE) as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_users():
    with open(USERS_FILE, "w") as f:
        json.dump(USERS, f, indent=2)

USERS = load_users()

def get_user(uid):
    uid = str(uid)
    if uid not in USERS:
        USERS[uid] = {
            "premium_until": 0,
            "warn_3day": False,
            "expiry_notified": False,
            "paid": False
        }
        save_users()
    return USERS[uid]

def is_premium(uid):
    u = get_user(uid)
    return u["premium_until"] > time.time()

def main_keyboard():
    kb = [
        [InlineKeyboardButton(
            "Buy Premium", callback_data="buy")],
        [InlineKeyboardButton(
            "My Status", callback_data="status")],
        [InlineKeyboardButton(
            "Help", callback_data="help")]
    ]
    return InlineKeyboardMarkup(kb)

def buy_keyboard():
    kb = [
        [InlineKeyboardButton(
            "Pay with UPI", callback_data="upi")],
        [InlineKeyboardButton(
            "Back", callback_data="back")]
    ]
    return InlineKeyboardMarkup(kb)

def renew_keyboard():
    kb = [
        [InlineKeyboardButton(
            "Renew Now", callback_data="buy")]
    ]
    return InlineKeyboardMarkup(kb)
    async def start(update: Update, context):
    u = update.effective_user
    get_user(u.id)
    txt = (
        "Welcome to Premium Bot!\n\n"
        "Price: Rs.99 / 30 Days\n\n"
        "Choose option:"
    )
    if update.message:
        await update.message.reply_text(
            txt,
            reply_markup=main_keyboard()
        )
    else:
        q = update.callback_query
        await q.answer()
        await q.edit_message_text(
            txt,
            reply_markup=main_keyboard()
        )

async def button_handler(update, context):
    q = update.callback_query
    await q.answer()
    data = q.data
    uid = q.from_user.id
    if data == "buy":
        txt = (
            "Premium Plan\n\n"
            "Price: Rs.99\n"
            "Days: 30 Days\n\n"
            "Pay karo:"
        )
        await q.edit_message_text(
            txt,
            reply_markup=buy_keyboard()
        )
    elif data == "status":
        u = get_user(uid)
        left = u["premium_until"] - time.time()
        if left > 0:
            days = int(left // 86400)
            txt = f"Premium Active!\nLeft: {days} Days"
        else:
            txt = "No Premium. Buy Now!"
        await q.edit_message_text(
            txt,
            reply_markup=main_keyboard()
        )
    elif data == "help":
        txt = "Help ke liye Admin ko msg karo."
        await q.edit_message_text(
            txt,
            reply_markup=main_keyboard()
        )
    elif data == "back":
        await start(update, context)
    elif data == "upi":
        txt = (
            f"Pay Rs.99 on UPI:\n{UPI_ID}\n\n"
            "Pay karke screenshot bhejo."
        )
        await q.edit_message_text(
            txt,
            reply_markup=buy_keyboard()
        )

async def handle_photo(update, context):
    uid = update.effective_user.id
    u = update.effective_user
    name = u.first_name
    txt = (
        f"New Payment Proof!\n"
        f"User: {name}\n"
        f"ID: {uid}\n\n"
        "Approve karne ke liye:"
    )
    kb = [
        [InlineKeyboardButton(
            "Approve", callback_data=f"ap_{uid}")],
        [InlineKeyboardButton(
            "Reject", callback_data=f"rj_{uid}")]
    ]
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=txt,
        reply_markup=InlineKeyboardMarkup(kb)
    )
    await update.message.reply_text(
        "Screenshot mil gaya! Admin check karega."
    )

async def admin_button(update, context):
    q = update.callback_query
    await q.answer()
    data = q.data
    if data.startswith("ap_"):
        uid = data[3:]
        u = get_user(uid)
        u["premium_until"] = time.time() + 86400 * DAYS
        u["warn_3day"] = False
        u["expiry_notified"] = False
        u["paid"] = True
        save_users()
        await context.bot.send_message(
            chat_id=int(uid),
            text="Premium Approved! Link:"
        )
        await context.bot.send_message(
            chat_id=int(uid),
            text=PREMIUM_LINK
        )
        await q.edit_message_text("Approved!")
    if data.startswith("rj_"):
        uid = data[3:]
        await context.bot.send_message(
            chat_id=int(uid),
            text="Payment Rejected.  try again ."
        )
        await q.edit_message_text("Rejected!")
        async def check_premium(update, context):
    uid = update.effective_user.id
    if is_premium(uid):
        await update.message.reply_text(
            "You are Premium!"
        )
    else:
        await update.message.reply_text(
            "You are not Premium."
        )

async def expiry_checker(bot):
    while True:
        await asyncio.sleep(3600)
        now = time.time()
        for uid, u in list(USERS.items()):
            pu = u.get("premium_until", 0)
            if pu == 0:
                continue
            left = pu - now
            if 0 < left <= 259200:
                if not u.get("warn_3day"):
                    u["warn_3day"] = True
                    save_users()
                    try:
                        await bot.send_message(
                            chat_id=int(uid),
                            text="Expiry Alert! Renew soon!",
                            reply_markup=renew_keyboard()
                        )
                    except:
                        pass
            if pu < now:
                if not u.get("expiry_notified"):
                    u["expiry_notified"] = True
                    save_users()
                    try:
                        await bot.send_message(
                            chat_id=int(uid),
                            text="PREMIUM EXPIRED! Buy Again!",
                            reply_markup=renew_keyboard()
                        )
                    except:
                        pass

async def on_startup(app):
    asyncio.create_task(
        expiry_checker(app.bot)
    )

def main():
    app = Application.builder().token(
        TOKEN
    ).build()
    app.add_handler(
        CommandHandler("start", start)
    )
    app.add_handler(
        CommandHandler("status", check_premium)
    )
    app.add_handler(
        CallbackQueryHandler(button_handler)
    )
    app.add_handler(
        CallbackQueryHandler(admin_button)
    )
    app.add_handler(
        MessageHandler(
            filters.PHOTO, handle_photo
        )
    )
    app.post_init = on_startup
    app.run_polling()

if __name__ == "__main__":
    main()
