import os
import json
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

DATA_FILE = "files.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

CAPTION = "☑️ 𝐅𝐢𝐥𝐞𝐬 𝐃𝐞𝐥𝐢𝐯𝐞𝐫𝐲 𝐒𝐮𝐜𝐜𝐞𝐬𝐬𝐟𝐮𝐥𝐥𝐲!"

async def send_file_to_user(message, file_info):
    ftype = file_info.get("type")
    fid = file_info.get("file_id")
    if ftype == "photo":
        await message.reply_photo(photo=fid, caption=CAPTION)
    elif ftype == "video":
        await message.reply_video(video=fid, caption=CAPTION)
    elif ftype == "document":
        await message.reply_document(document=fid, caption=CAPTION)
    elif ftype == "audio":
        await message.reply_audio(audio=fid, caption=CAPTION)
    else:
        await message.reply_text(CAPTION)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if args and args[0].startswith("file_"):
        key = args[0].replace("file_", "", 1)
        data = load_data()
        file_info = data.get(key)
        if file_info:
            await send_file_to_user(update.message, file_info)
        else:
            await update.message.reply_text("File not found!")
        return
    await update.message.reply_text("Welcome! Send /start with file link to get file.")

async def handle_admin_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    msg = update.message
    file_info = None
    if msg.photo:
        file_info = {"type": "photo", "file_id": msg.photo[-1].file_id}
    elif msg.video:
        file_info = {"type": "video", "file_id": msg.video.file_id}
    elif msg.document:
        file_info = {"type": "document", "file_id": msg.document.file_id}
    elif msg.audio:
        file_info = {"type": "audio", "file_id": msg.audio.file_id}
    else:
        return
    data = load_data()
    new_id = str(len(data) + 1)
    while new_id in data:
        new_id = str(int(new_id) + 1)
    data[new_id] = file_info
    save_data(data)
    bot_username = (await context.bot.get_me()).username
    link = f"https://t.me/{bot_username}?start=file_{new_id}"
    await msg.reply_text(f"Your file link:\n{link}")

async def handle_user_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id == ADMIN_ID:
        return
    await update.message.reply_text("Send file link to get file.")

async def run_bot():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO | filters.Document.ALL | filters.AUDIO, handle_admin_file))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_user_text))
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(run_bot())
