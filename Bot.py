import os, json, threading, asyncio, time
from datetime import date
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ... , ChatMemberUpdatedHandler
TOKEN = os.environ.get("TOKEN")ChatMemberUpdatedHandler
BOT_USERNAME = "ULTIMATES_HUB_BOT"
CHANNEL_ID = "@ULTIMATE_HUB_ZONE"
CHANNEL_LINK = "https://t.me/ULTIMATE_HUB_ZONE"
ADMIN_ID = 9162015834
ADMIN_USERNAME = "@SILENT_PAWS_0"
ADMIN_LINK = "https://t.me/SILENT_PAWS_0"
UPI_ID = "myselfluffy@ptyes"
SECOND_LINK = "https://t.me/+IPnoFgpKC5VlN2Jl"
DATA_FILE = "files.json"
USERS_FILE = "users.json"
SETTINGS_FILE = "settings.json"
FREE_LIMIT = 3
REFER_NEED = 10
GROUP_ID = -1004443382093
GROUP_INVITE_CACHE = {}
async def get_my_group_link(context, user_id):
    try:
        if user_id in GROUP_INVITE_CACHE:
            return GROUP_INVITE_CACHE[user_id]
        invite = await context.bot.create_chat_invite_link(GROUP_ID, name=f"ref_{user_id}")
        GROUP_INVITE_CACHE[user_id] = invite.invite_link
        return invite.invite_link
    except Exception as e:
        print("Invite error:", e)
        return "https://t.me/+dUxYF9T0BotjMDU9"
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

# Album ke liye - ek saath aayi photo ko jama karne ke liye
PENDING_ALBUMS = {}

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
        USERS[uid] = {"views": 0, "date": today, "premium_until": 0, "referrals": 0, "referred_by": None, "refer_rewarded": False}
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
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🌟 Get Premium", callback_data="get_premium")],
        [InlineKeyboardButton("👥 Refer Friends for Free Premium", callback_data="refer")],
    ])

def payment_method_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💳 UPI Payment", callback_data="upi_plans")],
        [InlineKeyboardButton("« Back", callback_data="back_limit")],
    ])

def plans_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("1 Day - ₹50", callback_data="plan_1"), InlineKeyboardButton("1 Month - ₹199", callback_data="plan_30")],
        [InlineKeyboardButton("3 Month - ₹399", callback_data="plan_90"), InlineKeyboardButton("12 Month - ₹999", callback_data="plan_365")],
        [InlineKeyboardButton("« Back", callback_data="get_premium")],
    ])

def limit_text():
    return f"⚠️ Daily Limit Reached ⚠️\n\nYou have exhausted your free daily limit of {FREE_LIMIT} files.\nThis link requires premium access to view files.\n\nUpgrade now to unlock unlimited content!"

async def send_file_to_user(message, fid, uid):
    u = get_user(uid)
    if not is_premium(uid) and u["views"] >= FREE_LIMIT:
        await message.reply_text(limit_text(), reply_markup=limit_keyboard())
        return False
    if fid in FILES:
        d = FILES[fid]
        # Naya album format - list
        if "files" in d:
            for item in d["files"]:
                if item["type"] == "video":
                    await message.reply_video(video=item["id"], caption="☑️ 𝐅𝐢𝐥𝐞𝐬 𝐃𝐞𝐥𝐢𝐯𝐞𝐫𝐲 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥𝐥𝐲!\n\n⚠️ 𝐀𝐮𝐭𝐨-𝐃𝐞𝐥𝐞𝐭𝐞: 𝐅𝐢𝐥𝐞𝐬 𝐰𝐢𝐥𝐥 𝐛𝐞 𝐝𝐞𝐥𝐞𝐭𝐞𝐝 𝐚𝐟𝐭𝐞𝐫 𝟏𝟓 𝐦𝐢𝐧𝐮𝐭𝐞𝐬.")
                    await message.reply_photo(photo=item["id"], caption="☑️ 𝐅𝐢𝐥𝐞𝐬 𝐃𝐞𝐥𝐢𝐯𝐞𝐫𝐲 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥𝐥𝐲!\n\n⚠️ 𝐀𝐮𝐭𝐨-𝐃𝐞𝐥𝐞𝐭𝐞: 𝐅𝐢𝐥𝐞𝐬 𝐰𝐢𝐥𝐥 𝐛𝐞 𝐝𝐞𝐥𝐞𝐭𝐞𝐝 𝐚𝐟𝐭𝐞𝐫 𝟏𝟓 𝐦𝐢𝐧𝐮𝐭𝐞𝐬.")
        else:
            # Purana single format
            if d["type"] == "video":
                await message.reply_video(video=item["id"], caption="☑️ 𝐅𝐢𝐥𝐞𝐬 𝐃𝐞𝐥𝐢𝐯𝐞𝐫𝐲 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥𝐥𝐲!\n\n⚠️ 𝐀𝐮𝐭𝐨-𝐃𝐞𝐥𝐞𝐭𝐞: 𝐅𝐢𝐥𝐞𝐬 𝐰𝐢𝐥𝐥 𝐛𝐞 𝐝𝐞𝐥𝐞𝐭𝐞𝐝 𝐚𝐟𝐭𝐞𝐫 𝟏𝟓 𝐦𝐢𝐧𝐮𝐭𝐞𝐬.")
                await message.reply_photo(photo=item["id"], caption="☑️ 𝐅𝐢𝐥𝐞𝐬 𝐃𝐞𝐥𝐢𝐯𝐞𝐫𝐲 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥𝐥𝐲!\n\n⚠️ 𝐀𝐮𝐭𝐨-𝐃𝐞𝐥𝐞𝐭𝐞: 𝐅𝐢𝐥𝐞𝐬 𝐰𝐢𝐥𝐥 𝐛𝐞 𝐝𝐞𝐥𝐞𝐭𝐞𝐝 𝐚𝐟𝐭𝐞𝐫 𝟏𝟓 𝐦𝐢𝐧𝐮𝐭𝐞𝐬.")
        if not is_premium(uid):
            u["views"] += 1
            save_users()
        return True
    return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    name = update.effective_user.first_name
    if context.args and context.args[0].startswith("ref_"):
        ref_id = context.args[0].replace("ref_", "")
        if ref_id != str(user_id):
            me = get_user(user_id)
            if not me.get("referred_by"):
                me["referred_by"] = ref_id
                save_users()
                ref_user = get_user(ref_id)
                ref_user["referrals"] = ref_user.get("referrals", 0) + 1
                save_users()
                if ref_user["referrals"] >= REFER_NEED and not ref_user.get("refer_rewarded"):
                    ref_user["refer_rewarded"] = True
                    ref_user["premium_until"] = max(ref_user["premium_until"], time.time()) + 86400
                    save_users()
                    try:
                        await context.bot.send_message(chat_id=int(ref_id), text=f"🎉 Congratulations! You referred {REFER_NEED} friends.\nYou got 1 Day Premium FREE!")
                    except: pass
        await update.message.reply_text(f"Hello {name} 👋\nWelcome! Send any file link to watch.")
        return
    if context.args and context.args[0].startswith("file_"):
        fid = context.args[0].replace("file_", "")
        try:
            member = await context.bot.get_chat_member(CHANNEL_ID, user_id)
            if member.status in ["left", "kicked"]:
                raise Exception("not joined")
        except:
            keyboard = [[InlineKeyboardButton("✅ Join Channel", url=CHANNEL_LINK)], [InlineKeyboardButton("🔄 Check", callback_data=f"check_{fid}")]]
            await update.message.reply_text("To watch this video, please join our channel first 👇", reply_markup=InlineKeyboardMarkup(keyboard))
            return
        await send_file_to_user(update.message, fid, user_id)
    else:
        if user_id != ADMIN_ID:
            keyboard = [[InlineKeyboardButton("✅ Join Group", url=SECOND_LINK)]]
            await update.message.reply_text(f"Hello {name} 👋\n\nTo use this bot, please join our Group first 👇", reply_markup=InlineKeyboardMarkup(keyboard))
            return
        await update.message.reply_text("Send me Video/Photo, I will make its link.\n\nCommands:\n/setqr - Send QR photo with this caption\n/addpremium <user_id> <days>\n/myplan\n/stats")

async def check_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    uid = query.from_user.id
    data = query.data
    if data == "get_premium":
        await query.message.reply_text("🌟 Choose Payment Method\n\nSelect How You Would Like To Pay For Premium Access", reply_markup=payment_method_keyboard())
        return
    if data == "upi_plans":
        await query.message.reply_text("🌟 Choose A UPI Payment Plan\n\nSelect The Plan That Suits Your Needs", reply_markup=plans_keyboard())
        return
    if data == "back_limit":
        await query.message.reply_text(limit_text(), reply_markup=limit_keyboard())
        return
    if data == "refer":
        link = f"https://t.me/{BOT_USERNAME}?start=ref_{uid}"
        refs = get_user(uid).get("referrals", 0)
        await query.message.reply_text(f"👥 Refer Friends for Free Premium\n\nShare this link with your friends:\n{link}\n\nYour Referrals: {refs}/{REFER_NEED}\nRefer {REFER_NEED} friends and get 1 Day Premium FREE!")
        return
    if data == "paid":
        await query.message.reply_text(f"✅ Thank you!\n\nPlease send your payment screenshot to {ADMIN_USERNAME}.\nYour Premium will be activated after verification.\n\nYour User ID: {uid}")
        try:
            await update.callback_query.bot.send_message(chat_id=ADMIN_ID, text=f"🔔 New Payment Claim\nUser: {uid}\nName: {query.from_user.first_name}\nUser ne 'I've Paid' dabaya hai. Screenshot check karo.")
        except: pass
        return
    if data.startswith("plan_"):
        p = PLANS[data]
        txn = f"INSTA-{uid}_{int(time.time())}"
        text = f"✦ PREMIUM PAYMENT\n\n▫️ AMOUNT: ₹{p['price']}\n≡ VALIDITY: {p['validity']}\n▫️ TRANSACTION:\n{txn}\n\n≡ SCAN THIS QR WITH ANY UPI APP TO PAY.\n\n≡ IF YOU ARE NOT ABLE TO PAY IN THIS QR CODE PLEASE TRY WITH PAYTM, PHONEPAY OR ANY OTHER UPI APP, YOU MAY FACE ISSUE WITH GOOGLE PAY APP\n\n✦ ONCE PAID, TAP 'I'VE PAID BUTTON' BELOW\n≡ THIS QR WILL EXPIRE IN 5 MINUTES"
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ I've Paid", callback_data="paid")],
            [InlineKeyboardButton("📞 Contact Support", url=ADMIN_LINK)],
        ])
        if SETTINGS.get("qr_id"):
            await query.message.reply_photo(photo=SETTINGS["qr_id"], caption=text, reply_markup=kb)
        else:
            await query.message.reply_text(text + f"\n\nUPI ID: {UPI_ID}", reply_markup=kb)
        return
    if data == "check_joined":
        await query.message.reply_text("Joined ✅ Now send photo, I will make link.")
        return
    if data.startswith("check_"):
        fid = data.replace("check_", "")
        try:
            member = await context.bot.get_chat_member(CHANNEL_ID, uid)
            if member.status in ["left", "kicked"]:
                await query.message.reply_text("Please join channel first!")
                return
        except:
            await query.message.reply_text("Please join channel first!")
            return
        await send_file_to_user(query.message, fid, uid)

async def flush_album(group_id, chat_id, bot):
    await asyncio.sleep(3)
    if group_id not in PENDING_ALBUMS:
        return
    items = PENDING_ALBUMS.pop(group_id)
    if not items:
        return
    code = str(len(FILES) + 1)
    FILES[code] = {"files": items}
    save_files()
    link = f"https://t.me/{BOT_USERNAME}?start=file_{code}"
    await bot.send_message(chat_id=chat_id, text=f"Here is your link ({len(items)} files):\n{link}")

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        keyboard = [[InlineKeyboardButton("✅ Join Group", url=SECOND_LINK)]]
        await update.message.reply_text("Hello 👋\n\nTo use this bot, please join our Group first 👇", reply_markup=InlineKeyboardMarkup(keyboard))
        return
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
    if not fid:
        return
    # Agar media group hai - matlab ek saath bheji hui photo
    group_id = update.message.media_group_id
    if group_id:
        if group_id not in PENDING_ALBUMS:
            PENDING_ALBUMS[group_id] = []
            asyncio.create_task(flush_album(group_id, update.effective_chat.id, context.bot))
        PENDING_ALBUMS[group_id].append({"id": fid, "type": ftype})
        return
    # Akela photo/video - pehle jaisa
    code = str(len(FILES) + 1)
    FILES[code] = {"files": [{"id": fid, "type": ftype}]}
    save_files()
    link = f"https://t.me/{BOT_USERNAME}?start=file_{code}"
    await update.message.reply_text(f"Here is your link:\n{link}")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id == ADMIN_ID: return
    keyboard = [[InlineKeyboardButton("✅ Join Group", url=SECOND_LINK)]]
    await update.message.reply_text("Hello 👋\n\nTo use this bot, please join our Group first 👇", reply_markup=InlineKeyboardMarkup(keyboard))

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
        await context.bot.send_message(chat_id=int(target), text=f"🎉 You got {days} days Premium!\nNow you can watch unlimited videos/photos.")
    except: pass

async def myplan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    u = get_user(uid)
    if is_premium(uid):
        await update.message.reply_text(f"👑 You are Premium User!\nTime Left: {premium_left(uid)}")
    else:
        left_free = max(0, FREE_LIMIT - u["views"])
        await update.message.reply_text(f"You are Free User.\nFree views left today: {left_free}/{FREE_LIMIT}\n\nUpgrade to unlock unlimited!", reply_markup=limit_keyboard())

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
    app.add_handler(ChatMemberUpdatedHandler(on_channel_join, ChatMemberUpdatedHandler.CHAT_MEMBER))
    app.run_polling()
async def on_channel_join(update, context):
    try:
        member = update.chat_member
        if member.chat.id != GROUP_ID:
            return
        if member.new_chat_member.status not in ["member", "administrator"]:
            return
        invite = member.invite_link
        if not invite:
            return
        name = invite.name or ""
        if not name.startswith("ref_"):
            return
        inviter_id = name.replace("ref_", "")
        if inviter_id in USERS:
            USERS[inviter_id]["referrals"] = USERS[inviter_id].get("referrals", 0) + 1
            save_users()
            try:
                await context.bot.send_message(int(inviter_id), f"🎉 New referral! Friend joined group.\n📊 Your Referrals: {USERS[inviter_id]['referrals']}/{REFER_NEED}")
            except:
                pass
    except Exception as e:
        print("join error:", e)
if __name__ == "__main__":
    main()
