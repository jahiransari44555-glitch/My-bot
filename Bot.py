import os, json, threading, asyncio, time
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

TOKEN = os.environ.get("TOKEN")
BOT_USERNAME = "ULTIMATES_HUB_BOT"
CHANNEL_ID = "@ULTIMATE_HUB_ZONE"
CHANNEL_LINK = "https://t.me/ULTIMATE_HUB_ZONE"
ADMIN_ID = 9162015834
ADMIN_USERNAME = "@SILENT_PAWS_0"
UPI_ID = "myselfluffy@ptyes"
SECOND_LINK = "https://t.me/+IPnoFgpKC5VlN2Jl"
DATA_FILE = "files.json"
USERS_FILE = "users.json"
SETTINGS_FILE = "settings.json"
FREE_LIMIT = 3

PLANS = {
    "plan_1": {"name": "1 Day", "price": 49, "days": 1},
    "plan_30": {"name": "1 Month", "price": 199, "days": 30},
    "plan_90": {"name": "3 Month", "price": 399, "days": 90},
    "plan_365": {"name": "12 Month", "price": 999, "days": 365},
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
    if uid not in USERS:
        USERS[uid] = {"views": 0, "premium_until": 0}
    return USERS[uid]

def is_premium(uid):
    u = get_user(uid)
    return u["premium_until"] > time.time()

def premium_left(uid):
    u = get_user(uid)
    left = u["premium_until"] - time.time()
    if left <= 0: return "Khatam"
    if left < 86400: return f"{int(left//3600)} ghante bache"
    return f"{int(left//86400)} din bache"

def show_plans_text():
    return f"🔥 PREMIUM PLANS 🔥\n\n1 Day - ₹50\n1 Month - ₹199\n3 Month - ₹399\n12 Month - ₹999\n\nPlan select karo 👇"

def plans_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("1 Day - ₹50", callback_data="plan_1")],
        [InlineKeyboardButton("1 Month - ₹199", callback_data="plan_30")],
        [InlineKeyboardButton("3 Month - ₹399", callback_data="plan_90")],
        [InlineKeyboardButton("12 Month - ₹999", callback_data="plan_365")],
    ])

async def send_file_to_user(message, fid, uid):
    u = get_user(uid)
    if not is_premium(uid) and u["views"] >= FREE_LIMIT:
        await message.reply_text(f"❌ Free limit khatam!\nTumne {FREE_LIMIT} free video/photo dekh liye.\n\nAage dekhne ke liye Premium lo 👇\n\n{show_plans_text()}", reply_markup=plans_keyboard())
        return False
    if fid in FILES:
        d = FILES[fid]
        if d["type"] == "video":
            await message.reply_video(video=d["id"])
        else:
            await message.reply_photo(photo=d["id"])
        if not is_premium(uid):
            u["views"] += 1
            save_users()
        return True
    return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    name = update.effective_user.first_name
    if context.args and context.args[0].startswith("file_"):
        fid = context.args[0].replace("file_", "")
        try:
            member = await context.bot.get_chat_member(CHANNEL_ID, user_id)
            if member.status in ["left", "kicked"]:
                raise Exception("not joined")
        except:
            keyboard = [[InlineKeyboardButton("✅ Channel Join Karo", url=CHANNEL_LINK)], [InlineKeyboardButton("🔄 Check Karo", callback_data=f"check_{fid}")]]
            await update.message.reply_text("Video dekhne ke liye pehle channel join karo 👇", reply_markup=InlineKeyboardMarkup(keyboard))
            return
        await send_file_to_user(update.message, fid, user_id)
    else:
        if user_id != ADMIN_ID:
            keyboard = [[InlineKeyboardButton("✅ Group Join Karo", url=SECOND_LINK)]]
            await update.message.reply_text(f"Hello {name} 👋\n\nBot use karne ke liye pehle hamara Group join karo 👇", reply_markup=InlineKeyboardMarkup(keyboard))
            return
        await update.message.reply_text("Mujhe Video/Photo bhejo, mai uska link bana dunga\n\nCommands:\n/setqr - QR set karne ke liye QR photo bhejte time caption me likho\n/addpremium <user_id> <days>\n/myplan")

async def check_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "check_joined":
        await query.message.reply_text("Join ho gaya ✅ Ab photo bhejo, link bana dunga.")
        return
    if query.data.startswith("plan_"):
        p = PLANS[query.data]
        text = f"✅ Tumne select kiya: {p['name']} - ₹{p['price']}\n\n💳 QR Scan karke Payment karo:\nUPI ID: `{UPI_ID}`\nAmount: ₹{p['price']}\n\nPayment karke screenshot {ADMIN_USERNAME} ko bhejo.\nAdmin tumko Premium de dega.\n\nNote: Apna User ID bhi bhejo - `{query.from_user.id}`"
        if SETTINGS.get("qr_id"):
            await query.message.reply_photo(photo=SETTINGS["qr_id"], caption=text)
        else:
            await query.message.reply_text(text)
        return
    if query.data.startswith("check_"):
        fid = query.data.replace("check_", "")
        try:
            member = await context.bot.get_chat_member(CHANNEL_ID, query.from_user.id)
            if member.status in ["left", "kicked"]:
                await query.message.reply_text("Pehle channel join karo!")
                return
        except:
            await query.message.reply_text("Pehle channel join karo!")
            return
        await send_file_to_user(query.message, fid, query.from_user.id)

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        keyboard = [[InlineKeyboardButton("✅ Group Join Karo", url=SECOND_LINK)]]
        await update.message.reply_text("Hello 👋\n\nBot use karne ke liye pehle hamara Group join karo 👇", reply_markup=InlineKeyboardMarkup(keyboard))
        return
    # Agar caption me /setqr hai to QR save karo
    if update.message.caption and "/setqr" in update.message.caption:
        if update.message.photo:
            SETTINGS["qr_id"] = update.message.photo[-1].file_id
            save_settings()
            await update.message.reply_text("✅ QR Code set ho gaya! Ab user ko plan dabane pe ye QR dikhega.")
            return
    fid = None; ftype = None
    if update.message.video:
        fid = update.message.video.file_id; ftype = "video"
    if update.message.photo:
        fid = update.message.photo[-1].file_id; ftype = "photo"
    if fid:
        code = str(len(FILES) + 1)
        FILES[code] = {"id": fid, "type": ftype}
        save_files()
        link = f"https://t.me/{BOT_USERNAME}?start=file_{code}"
        await update.message.reply_text(f"Here is your link:\n{link}")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id == ADMIN_ID:
        return
    keyboard = [[InlineKeyboardButton("✅ Group Join Karo", url=SECOND_LINK)]]
    await update.message.reply_text("Hello 👋\n\nBot use karne ke liye pehle hamara Group join karo 👇", reply_markup=InlineKeyboardMarkup(keyboard))

async def addpremium(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID: return
    try:
        target = str(context.args[0]); days = int(context.args[1])
    except:
        await update.message.reply_text("Use: /addpremium <user_id> <days>")
        return
    u = get_user(target)
    base = max(u["premium_until"], time.time())
    u["premium_until"] = base + days*86400
    save_users()
    await update.message.reply_text(f"✅ User {target} ko {days} din Premium de diya!")
    try:
        await context.bot.send_message(chat_id=int(target), text=f"🎉 Tumko {days} din ka Premium mil gaya!\nAb unlimited dekh sakte ho.")
    except: pass

async def myplan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    u = get_user(uid)
    if is_premium(uid):
        await update.message.reply_text(f"👑 Tum Premium user ho!\nBacha hua time: {premium_left(uid)}")
    else:
        left_free = max(0, FREE_LIMIT - u["views"])
        await update.message.reply_text(f"Free User ho.\nFree views bache: {left_free}/{FREE_LIMIT}\n\n{show_plans_text()}", reply_markup=plans_keyboard())

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID: return
    total_users = len(USERS)
    premium_users = sum(1 for u in USERS.values() if u["premium_until"] > time.time())
    await update.message.reply_text(f"📊 Stats:\nTotal Users: {total_users}\nPremium Users: {premium_users}\nTotal Files: {len(FILES)}")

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
    app.add_handler(CallbackQueryHandler(check_join))
    app.add_handler(MessageHandler(filters.VIDEO | filters.PHOTO, handle_file))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.run_polling()

if __name__ == "__main__":
    main()
