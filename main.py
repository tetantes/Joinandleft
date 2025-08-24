import logging
import json
import os
from telegram import Update, ChatMemberUpdated, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, ChatMemberHandler

BOT_TOKEN = "7577791945:AAEs_Qp1qN8I_0omA39UDOH5Bc4LCIE7NQ4"
ADMIN_IDS = [6011460052]  # Your Telegram user ID
CHAT_FILE = "chats.json"

logging.basicConfig(level=logging.INFO)

# Load chat IDs
def load_chats():
    if os.path.exists(CHAT_FILE):
        with open(CHAT_FILE, "r") as f:
            return set(json.load(f))
    return set()

# Save chat IDs
def save_chats(chats):
    with open(CHAT_FILE, "w") as f:
        json.dump(list(chats), f)

# Delete join/left messages
async def delete_service(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if update.message.new_chat_members or update.message.left_chat_member:
            await update.message.delete()
    except Exception as e:
        logging.error(f"Failed to delete service message: {e}")

# /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    bot = context.bot
    username = (await bot.get_me()).username
    msg = (
        f"👋 Hello! I’m **{username}**, your group assistant bot.\n\n"
        "🧹 I automatically remove system messages like users joining or leaving your group — keeping your chats clean and distraction-free.\n\n"
        "➕ Use the button below to add me to your group.\n"
        "📢 Stay updated with the latest news and improvements via our updates channel."
    )
    keyboard = [
        [
            InlineKeyboardButton("➕ Add me to your group", url=f"https://t.me/{username}?startgroup&admin=delete_messages+manage_chat"),
        ],
        [
            InlineKeyboardButton("📢 Updates Channel", url="https://t.me/hamsterhackforairdrop"),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(msg, parse_mode='Markdown', reply_markup=reply_markup)

# /help command
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🛠 **Bot Help Guide**\n\n"
        "• This bot automatically deletes 'user joined' and 'user left' messages from your group.\n"
        "• To enable it, just add the bot as an admin with **Delete Messages** permission.\n"
        "• Only bot admins can use the /broadcast command to send announcements to all groups.\n\n"
        "If you need support or updates, check out the updates channel.",
        parse_mode='Markdown'
    )

# /broadcast (admins only)
async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        return await update.message.reply_text("🚫 You're not authorized.")
    msg = " ".join(context.args)
    if not msg:
        return await update.message.reply_text("Usage: /broadcast your_message_here")
    sent = 0
    for chat_id in context.bot_data.get("chats", []):
        try:
            await context.bot.send_message(chat_id, msg)
            sent += 1
        except:
            pass
    await update.message.reply_text(f"✅ Sent to {sent} chats.")

# Track chats for broadcast
async def track_chats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if "chats" not in context.bot_data:
        context.bot_data["chats"] = load_chats()
    context.bot_data["chats"].add(chat_id)
    save_chats(context.bot_data["chats"])

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.bot_data["chats"] = load_chats()

    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS | filters.StatusUpdate.LEFT_CHAT_MEMBER, delete_service))
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(MessageHandler(filters.TEXT & filters.ChatType.GROUPS, track_chats))

    print("✅ Bot is running...")
    app.run_polling()