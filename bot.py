import logging
import pandas as pd
import os
from datetime import datetime

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

if not TELEGRAM_TOKEN:
    raise ValueError("Missing TELEGRAM_TOKEN")

logging.basicConfig(level=logging.INFO)

def log_workout(status):
    data = {
        "date": [datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
        "status": [status]
    }

    df = pd.DataFrame(data)
    df.to_csv(
        "workout_log.csv",
        mode="a",
        header=not os.path.isfile("workout_log.csv"),
        index=False
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔥 Bot Ready\nUse /check")

async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Yes ✅", callback_data="yes")],
        [InlineKeyboardButton("No ❌", callback_data="no")]
    ]

    await update.message.reply_text(
        "Did you workout today?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "yes":
        log_workout("Yes")
        await query.edit_message_text("Good. Keep going.")
    else:
        log_workout("No")
        await query.edit_message_text("No excuses. Do it.")

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("check", check))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.run_polling()

if __name__ == "__main__":
    main()