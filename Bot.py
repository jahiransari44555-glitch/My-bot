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
DEMO_LINK_1 = "https://t.me/+49jBwk9tbzI1MDM1"
DEMO_LINK_2 = "https://t.me/+dUxYF9T0BotjMDU9"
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

PENDING_BATCH = []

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
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💳 Renew Now!!!", callback_data="get_premium")],
        [InlineKeyboardButton("📺 Demo 1", url=DEMO_LINK_1), InlineKeyboardButton("📺 Demo 2", url=DEMO_LINK_2)],
    ])
def start_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("👑 My Plan", callback_data="myplan_btn"), InlineKeyboardButton("🌟 Get Premium", callback_data="get_premium")],
        [InlineKeyboardButton("👥 Refer & Earn Free Premium", callback_data="refer")],
    ])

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
        if d.get("type") == "batch":
            for item in d["items"]:
                sent = None
                if item["type"] == "video":
                    sent = await message.reply_video(video=item["id"])
                else:
                    sent = await message.reply_photo(photo=item["id"])
                auto_del(bot, message.chat_id, sent)
            if not is_premium(uid):
                u["views"] += 1
                save_users()
            warn = await message.reply_text("⚠️ Ye files 10 minute me auto-delete ho jayengi!\nJaldi dekh lo / save kar lo.")
            auto_del(bot, message.chat_id, warn)
            return True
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

async def expiry_checker(bot):
    while True:
        await asyncio.sleep(3600)
        now = time.time()
        for uid, u in list(USERS.items()):
            pu = u.get("premium_until", 0)
            if pu == 0: continue
            left = pu - now
            if 0 < left <= 3*86400 and not u.get("warn_3day"):
                u["warn_3day"] = True
                save_users()
                try:
                    await bot.send_message(chat_id=int(uid), text=f"⚠️ Subscription Expiry Alert! ⚠️\n\n━━━━━━━━━━━━━━━━━━\nYour premium access for the following channel(s) ⌛ will expire in less than 3 days:\n\n📺 {PREMIUM_CHANNEL_NAME}\n\n━━━━━━━━━━━━━━━━━━\n💡 Renew soon to continue enjoying premium features!", reply_markup=renew_keyboard())
                except: pass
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
                    ref_user["refer_rewarded"] = True
                    ref_user["premium_until"] = max(ref_user["premium_until"], time.time()) + 86400
                    ref_user["expiry_notified"] = False; ref_user["warn_3day"] = False
                    save_users()
                    try:
                        m = await bot.send_message(chat_id=int(ref_id), text=f"🎉 Congratulations! You referred {REFER_NEED} friends.\nYou got 1 Day Premium FREE!")
                        auto_del(bot, int(ref_id), m)
                        await send_premium_link(bot, int(ref_id), 1)
                    except: pass
        await send_temp_text(update.message, f"Hello {name} 👋\nWelcome! Send any file link to watch.", bot, reply_markup=start_keyboard())
        return
    if context.args and context.args[0].startswith("file_"):
        fid = context.args[0].replace("file_", "")
        try:
            member = await bot.get_chat_member(CHANNEL_ID, user_id)
            if member.status in ["left", "kicked"]:
                raise Exception("not joined")
        except:
            keyboard = [[InlineKeyboardButton("✅ Join Channel", url=CHANNEL_LINK)], [InlineKeyboardButton("🔄 Check", callback_data=f"check_{fid}")]]
            m = await update.message.reply_text("To watch this video, please join our channel first 👇", reply_markup=InlineKeyboardMarkup(keyboard))
            auto_del(bot, update.message.chat_id, m)
            return
        await send_file_to_user(update.message, fid, user_id, bot)
    else:
        if user_id == ADMIN_ID:
            await send_temp_text(update.message, "Send me Video/Photo one by one.\nJab saare bhej do to /done likho, ek hi link ban jayega.\n\nCommands:\n/done - Batch ka link banao\n/cancel - Batch cancel karo\n/setqr - Send QR photo with this caption\n/addpremium <user_id> <days>\n/myplan\n/stats", bot)
        else:
            await send_temp_text(update.message, f"Hello {name} 👋\n\nWelcome to ULTIMATE HUB!\nSend any file link to watch.\n\nNeeche button pe click karo 👇", bot, reply_markup=start_keyboard())

async def check_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    data = query.data
    bot = context.bot
    chat_id = query.message.chat_id
    if data == "myplan_btn":
        u = get_user(uid)
        if is_premium(uid):
            m = await query.message.reply_text(f"👑 You are Premium User!\nTime Left: {premium_left(uid)}")
        else:
            left_free = max(0, FREE_LIMIT - u["views"])
            m = await query.message.reply_text(f"You are Free User.\nFree views left today: {left_free}/{FREE_LIMIT}\n\nUpgrade to unlock unlimited!", reply_markup=limit_keyboard())
        auto_del(bot, chat_id, m); return
    if data == "get_premium":
        m = await query.message.reply_text("🌟 Choose Payment Method\n\nSelect How You Would Like To Pay For Premium Access", reply_markup=payment_method_keyboard())
        auto_del(bot, chat_id, m); return
    if data == "upi_plans":
        m = await query.message.reply_text("🌟 Choose A UPI Payment Plan\n\nSelect The Plan That Suits Your Needs", reply_markup=plans_keyboard())
        auto_del(bot, chat_id, m); return
    if data == "back_limit":
        m = await query.message.reply_text(limit_text(), reply_markup=limit_keyboard())
        auto_del(bot, chat_id, m); return
    if data == "refer":
        link = f"https://t.me/{BOT_USERNAME}?start=ref_{uid}"
        refs = get_user(uid).get("referrals", 0)
        m = await query.message.reply_text(f"👥 Refer Friends for Free Premium\n\nShare this link with your friends:\n{link}\n\nYour Referrals: {refs}/{REFER_NEED}\nRefer {REFER_NEED} friends and get 1 Day Premium FREE!")
        auto_del(bot, chat_id, m); return
    if data == "paid":
        m = await query.message.reply_text(f"✅ Thank you!\n\nPlease send your payment screenshot to {ADMIN_USERNAME}.\nYour Premium will be activated after verification.\n\nYour User ID: {uid}")
        auto_del(bot, chat_id, m)
        try:
            m2 = await bot.send_message(chat_id=ADMIN_ID, text=f"🔔 New Payment Claim\nUser: {uid}\nName: {query.from_user.first_name}\nUser ne 'I've Paid' dabaya hai. Screenshot check karo.")
            auto_del(bot, ADMIN_ID, m2)
        except: pass
        return
    if data.startswith("plan_"):
        p = PLANS[data]
        txn = f"INSTA-{uid}_{int(time.time())}"
        text = f"✦ PREMIUM PAYMENT\n\n▫️ AMOUNT: ₹{p['price']}\n≡ VALIDITY: {p['validity']}\n▫️ TRANSACTION:\n{txn}\n\n≡ SCAN THIS QR WITH ANY UPI APP TO PAY.\n\n≡ IF YOU ARE NOT ABLE TO PAY IN THIS QR CODE PLEASE TRY WITH PAYTM, PHONEPAY OR ANY OTHER UPI APP, YOU MAY FACE ISSUE WITH GOOGLE PAY APP\n\n✦ ONCE PAID, TAP 'I'VE PAID BUTTON' BELOW\n≡ THIS QR WILL EXPIRE IN 5 MINUTES"
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("✅ I've Paid", callback_data="paid")],[InlineKeyboardButton("📞 Contact Support", url=ADMIN_LINK)]])
        if SETTINGS.get("qr_id"):
            m = await query.message.reply_photo(photo=SETTINGS["qr_id"], caption=text, reply_markup=kb)
        else:
            m = await query.message.reply_text(text + f"\n\nUPI ID: {UPI_ID}", reply_markup=kb)
        auto_del(bot, chat_id, m); return
    if data == "check_joined":
        m = await query.message.reply_text("Joined ✅ Now send photo, I will make link.")
        auto_del(bot, chat_id, m); return
    if data.startswith("check_"):
        fid = data.replace("check_", "")
        try:
            member = await bot.get_chat_member(CHANNEL_ID, uid)
            if member.status in ["left", "kicked"]:
                m = await query.message.reply_text("Please join channel first!"); auto_del(bot, chat_id, m); return
        except:
            m = await query.message.reply_text("Please join channel first!"); auto_del(bot, chat_id, m); return
        await send_file_to_user(query.message, fid, uid, bot)

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bot = context.bot
    if update.effective_user.id != ADMIN_ID:
        await send_temp_text(update.message, "Only admin can upload files.", bot)
        return
    if update.message.caption and "/setqr" in update.message.caption:
        if update.message.photo:
            SETTINGS["qr_id"] = update.message.photo[-1].file_id
            save_settings()
            await send_temp_text(update.message, "✅ QR Code set ho gaya! Ab user ko plan dabane pe ye QR dikhega.", bot)
            return
    fid = None; ftype = None
    if update.message.video:
        fid = update.message.video.file_id; ftype = "video"
    if update.message.photo:
        fid = update.message.photo[-1].file_id; ftype = "photo"
    if fid:
        PENDING_BATCH.append({"id": fid, "type": ftype})
        await send_temp_text(update.message, f"✅ Added to batch! Total: {len(PENDING_BATCH)} files\nAb aur bhejo ya /done likho link banane ke liye.", bot)

async def done_batch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bot = context.bot
    if update.effective_user.id != ADMIN_ID: return
    if not PENDING_BATCH:
        await send_temp_text(update.message, "Batch khaali hai! Pehle video/photo bhejo.", bot)
        return
    code = str(len(FILES) + 1)
    FILES[code] = {"type": "batch", "items": list(PENDING_BATCH)}
    save_files()
    PENDING_BATCH.clear()
    link = f"https://t.me/{BOT_USERNAME}?start=file_{code}"
    m = await update.message.reply_text(f"✅ Batch Link Ready! ({len(FILES[code]['items'])} files)\n\nYaha hai tumhara ek hi link (10 min me delete ho jayega, turant copy karo):\n{link}")
    auto_del(bot, update.message.chat_id, m)

async def cancel_batch(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bot = context.bot
    if update.effective_user.id != ADMIN_ID: return
    PENDING_BATCH.clear()
    await send_temp_text(update.message, "❌ Batch cancel kar diya.", bot)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bot = context.bot
    if update.effective_user.id == ADMIN_ID: return
    await send_temp_text(update.message, "Send file link to watch.", bot)

async def addpremium(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bot = context.bot
    if update.effective_user.id != ADMIN_ID: return
    try:
        target = str(context.args[0]); days = int(context.args[1])
    except:
        await send_temp_text(update.message, "Use: /addpremium <user_id> <days>", bot); return
    u = get_user(target)
    base = max(u["premium_until"], time.time())
    u["premium_until"] = base + days*86400
    u["expiry_notified"] = False; u["warn_3day"] = False
    save_users()
    await send_temp_text(update.message, f"✅ User {target} ko {days} din Premium de diya!\nAb usko 1-time Premium Channel link bhej raha hu.", bot)
    await send_premium_link(bot, target, days)

async def myplan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bot = context.bot
    uid = update.effective_user.id
    u = get_user(uid)
    if is_premium(uid):
        await send_temp_text(update.message, f"👑 You are Premium User!\nTime Left: {premium_left(uid)}", bot)
    else:
        left_free = max(0, FREE_LIMIT - u["views"])
        await send_temp_text(update.message, f"You are Free User.\nFree views left today: {left_free}/{FREE_LIMIT}\n\nUpgrade to unlock unlimited!", bot)

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bot = context.bot
    if update.effective_user.id != ADMIN_ID: return
    total_users = len(USERS)
    premium_users = sum(1 for u in USERS.values() if u["premium_until"] > time.time())
    await send_temp_text(update.message, f"📊 Stats:\nTotal Users: {total_users}\nPremium Users: {premium_users}\nTotal Files: {len(FILES)}\nPending Batch: {len(PENDING_BATCH)}", bot)

async def on_startup(app):
    asyncio.create_task(expiry_checker(app.bot))

app_flask = Flask(__name__)
@app_flask.route("/")
def home(): return "Bot Chal Raha Hai!"
def run_flask():
    app_flask.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

def main():
    asyncio.set_event_loop(asyncio.new_event_loop())
    threading.Thread(target=run_flask, daemon=True).start()
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("addpremium", addpremium))
    app.add_handler(CommandHandler("myplan", myplan))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("done", done_batch))
    app.add_handler(CommandHandler("cancel", cancel_batch))
    app.add_handler(MessageHandler(filters.VIDEO | filters.
