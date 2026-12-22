import os, json, threading, asyncio, time, random
from datetime import date, datetime, timedelta
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

TOKEN = os.environ.get("TOKEN")
BOT_USERNAME = "ULTIMATES_HUB_BOT"
CHANNEL_ID = "@ULTIMATE_HUB_ZONE"
CHANNEL_LINK = "https://t.me/ULTIMATE_HUB_ZONE"
ADMIN_ID = 9162015834
ADMIN_USERNAME = "@SILENT_PAWS_0"
ADMIN_LINK = "https://t.me/SILENT_PAWS_0"
UPI_ID = "myselfluffy@ptyes"
SECOND_LINK = "https://t.me/+IPnoFgpKC5VlN2Jl"
PREMIUM_CHANNEL_ID = -1004316940448
PREMIUM_CHANNEL_NAME = "EXCLUSIVE NEW"
PREMIUM_FALLBACK_LINK = "https://t.me/+DSFb2dYJGARhNzI1"
DATA_FILE = "files.json"
USERS_FILE = "users.json"
SETTINGS_FILE = "settings.json"
FREE_LIMIT = 3
REFER_NEED = 10
DELETE_AFTER = 600

PLANS = {
    "plan_1": {"name": "1 Day", "price": 50, "days": 1, "validity": "1 day"},
    "plan_30": {"name": "1 Month", "price": 199, "days": 30, "validity": "30 days"},
    "plan_90": {"name": "3 Month", "price": 399, "days": 90, "validity": "3 months"},
    "plan_365": {"name": "12 Month", "price": 999, "days": 365, "validity": "12 months"},
}

try:
    with open(DATA_FILE) as f: FILES = json.load(f)
except: FILES = {}
try:
    with open(USERS_FILE) as f: USERS = json.load(f)
except: USERS = {}
try:
    with open(SETTINGS_FILE) as f: SETTINGS = json.load(f)
except: SETTINGS = {"qr_id": ""}

def save_files():
    with open(DATA_FILE, "w") as f: json.dump(FILES, f)
def save_users():
    with open(USERS_FILE, "w") as f: json.dump(USERS, f)
def save_settings():
    with open(SETTINGS_FILE, "w") as f: json.dump(SETTINGS, f)

def get_user(uid):
    uid = str(uid)
    today = str(date.today())
    if uid not in USERS:
        USERS[uid] = {"views": 0, "date": today, "premium_until": 0, "referrals": 0, "referred_by": None, "refer_rewarded": False, "expiry_notified": False, "warn_3day": False}
    if USERS[uid].get("date") != today:
        USERS[uid]["views"] = 0
        USERS[uid]["date"] = today
        save_users()
    return USERS[uid]

def is_premium(uid):
    return get_user(uid)["premium_until"] > time.time()

def premium_left(uid):
    left = get_user(uid)["premium_until"] - time.time()
    if left <= 0: return "Expired"
    if left < 86400: return f"{int(left//3600)} hours left"
    return f"{int(left//86400)} days left"

def limit_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("🌟 Get Premium", callback_data="get_premium")],[InlineKeyboardButton("👥 Refer Friends for Free Premium", callback_data="refer")]])
def payment_method_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("💳 UPI Payment", callback_data="upi_plans")],[InlineKeyboardButton("« Back", callback_data="back_limit")]])
def plans_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("1 Day - ₹50", callback_data="plan_1"), InlineKeyboardButton("1 Month - ₹199", callback_data="plan_30")],[InlineKeyboardButton("3 Month - ₹399", callback_data="plan_90"), InlineKeyboardButton("12 Month - ₹999", callback_data="plan_365")],[InlineKeyboardButton("« Back", callback_data="get_premium")]])
def limit_text():
    return f"⚠️ Daily Limit Reached ⚠️\n\nYou have exhausted your free daily limit of {FREE_LIMIT} files.\nThis link requires premium access to view files.\n\nUpgrade now to unlock unlimited content!"
def renew_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("💳 Renew Now!!!", callback_data="get_premium")]])

async def _del_one(bot, chat_id, msg_id):
    await asyncio.sleep(DELETE_AFTER)
    try: await bot.delete_message(chat_id=chat_id, message_id=msg_id)
    except: pass
def auto_del(bot, chat_id, msg):
    if msg is None: return msg
    try: asyncio.create_task(_del_one(bot, chat_id, msg.message_id))
    except: pass
    return msg
async def send_temp_text(message, text, bot, reply_markup=None):
    m = await message.reply_text(text, reply_markup=reply_markup)
    return auto_del(bot, message.chat_id, m)

async def send_file_to_user(message, fid, uid, bot):
    u = get_user(uid)
    if not is_premium(uid) and u["views"] >= FREE_LIMIT:
        await send_temp_text(message, limit_text(), bot, reply_markup=limit_keyboard())
        return False
    if fid in FILES:
        d = FILES[fid]
        sent = None
        if d["type"] == "video":
            sent = await message.reply_video(video=d["id"])
        else:
            sent = await message.reply_photo(photo=d["id"])
        auto_del(bot, message.chat_id, sent)
        if not is_premium(uid):
            u["views"] += 1
            save_users()
        warn = await message.reply_text("⚠️ Ye file 10 minute me auto-delete ho jayegi!\nJaldi dekh lo / save kar lo.")
        auto_del(bot, message.chat_id, warn)
        return True
    return False

async def send_premium_link(bot, user_id, days):
    try:
        link_obj = await bot.create_chat_invite_link(chat_id=PREMIUM_CHANNEL_ID, member_limit=1, expire_date=datetime.now() + timedelta(hours=24), name=f"Premium {user_id} {days}d")
        link = link_obj.invite_link
    except Exception as e:
        print(f"Invite link failed: {e}")
        link = PREMIUM_FALLBACK_LINK
    m = await bot.send_message(chat_id=int(user_id), text=f"🎉 You got {days} days Premium!\nNow you can watch unlimited videos/photos.\n\n🌟 Premium Channel Join Link (1-time use, turant join karo):\n{link}\n\n⚠️ Ye link sirf 1 baar kaam karega, kisi ko forward mat karna.")
    auto_del(bot, int(user_id), m)
    return link

# --- EXPIRY: 3 DAY WARN + EXPIRED + KICK ---
async def expiry_checker(bot):
    while True:
        await asyncio.sleep(3600)
        now = time.time()
        for uid, u in list(USERS.items()):
            pu = u.get("premium_until", 0)
            if pu == 0: continue
            left = pu - now
            # 3 din pehle warning - ek baar
            if 0 < left <= 3*86400 and not u.get("warn_3day"):
                u["warn_3day"] = True
                save_users()
                try:
                    await bot.send_message(chat_id=int(uid), text=f"⚠️ Subscription Expiry Alert! ⚠️\n\n━━━━━━━━━━━━━━━━━━\nYour premium access for the following channel(s) ⌛ will expire in less than 3 days:\n\n📺 {PREMIUM_CHANNEL_NAME}\n\n━━━━━━━━━━━━━━━━━━\n💡 Renew soon to continue enjoying premium features!", reply_markup=renew_keyboard())
                except: pass
            # Expire ho gaya
            if pu < now and not u.get("expiry_notified"):
                u["expiry_notified"] = True
                save_users()
                try:
                    await bot.send_message(chat_id=int(uid), text=f"⚠️ PREMIUM EXPIRED ⚠️\n\n❌ Your subscription for {PREMIUM_CHANNEL_NAME} has expired!!\n\n💫 Buy Again to Renew Subscription\n\n📞 Contact {ADMIN_USERNAME} if there's any problem", reply_markup=renew_keyboard())
                except: pass
                try:
                    await bot.ban_chat_member(chat_id=PREMIUM_CHANNEL_ID, user_id=int(uid))
                    await bot.unban_chat_member(chat_id=PREMIUM_CHANNEL_ID, user_id=int(uid))
                except Exception as e:
                    print(f"Kick failed {uid}: {e}")
                try:
                    await bot.send_message(chat_id=ADMIN_ID, text=f"🔔 Premium Expired\nUser: {uid}\nUsko Premium Channel se nikal diya gaya.")
                except: pass

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    name = update.effective_user.first_name
    bot = context.bot
    if context.args and context.args[0].startswith("ref_"):
        ref_id = context.args[0].replace("ref_", "")
        if ref_id != str(user_id):
            me = get_user(user_id)
            if not me.get("referred_by"):
                me["referred_by"] = ref_id
                save_users()
                ref_user = get_user(ref_id)
                ref_user["referrals"] = ref_user.get("referrals", 0) + 1
                ref_user["expiry_notified"] = False; ref_user["warn_3day"] = False
                save_users()
                if ref_user["referrals"] >= REFER_NEED and not ref_user.get("refer_rewarded"):
                    ref_user
