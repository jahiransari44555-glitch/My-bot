import os, json, threading, asyncio
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

TOKEN = os.environ.get("TOKEN")
BOT_USERNAME = "ULTIMATES_HUB_BOT"
CHANNEL_ID = "@ULTIMATE_HUB_ZONE"
CHANNEL_LINK = "https://t.me/ULTIMATE_HUB_ZONE"
DATA_FILE = "files.json"

try:
    with open(DATA_FILE) as f: FILES = json.load(f)
except: FILES = {}

def save():
    with open(DATA_FILE, "w") as f: json.dump(FILES, f)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if context.args and context.args[0].startswith("file_"):
        fid = context.args[0].replace("file_", "")
        try:
            member = await context.bot.get_chat_member(CHANNEL_ID, user_id)
            if member.status in ["left", "kicked"]:
                raise Exception("not joined")
        except:
            keyboard = [[InlineKeyboardButton("✅ Channel Join Karo", url=CHANNEL_LINK)], [InlineKeyboardButton("🔄 Jai Ho Check Karo", callback_data=f"check_{fid}")]]
            await update.message.reply_text("Video dekhne ke liye pehle channel join karo 👇", reply_markup=InlineKeyboardMarkup(keyboard))
            return
        if fid in FILES:
            d = FILES[fid]
            if d["type"] == "video":
                await update.message.reply_video(video=d["id"])
            else:
                await update.message.reply_photo(photo=d["id"])
    else:
        await update.message.reply_text("Mujhe Video/Photo bhejo, mai uska link bana dunga")

async def check_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    fid = query.data.replace("check_", "")
    try:
        member = await context.bot.get_chat_member(CHANNEL_ID, query.from_user.id)
        if member.status in ["left", "kicked"]:
            await query.message.reply_text("Pehle channel join karo!")
            return
    except:
        await query.message.reply_text("Pehle channel join karo!")
        return
    if fid in FILES:
        d = FILES[fid]
        if d["type"] == "video":
            await query.message.reply_video(video=d["id"])
        else:
            await query.message.reply_photo(photo=d["id"])

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    fid = None
    ftype = None
    if update.message.video:
        fid = update.message.video.file_id; ftype = "video"
    if update.message.photo:
        fid = update.message.photo[-1].file_id; ftype = "photo"
    if fid:
        code = str(len(FILES) + 1)
        FILES[code] = {"id": fid, "type": ftype}
        save()
        link = f"https://t.me/{BOT_USERNAME}?start=file_{code}"
        await update.message.reply_text(f"Here is your link:\n{link}")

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
    app.add_handler(CallbackQueryHandler(check_join))
    app.add_handler(MessageHandler(filters.VIDEO | filters.PHOTO, handle_file))
    app.run_polling()

if __name__ == "__main__":
    main()
