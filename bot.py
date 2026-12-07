"""Telegram-бот: курси НБУ та конвертація валют у гривню."""

import logging
import os

from dotenv import load_dotenv
from telegram import ReplyKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from nbu import CURRENCIES, RatesCache, RatesUnavailable, parse_amount

RATES_BUTTON = "Актуальний курс"
CONVERT_BUTTON = "Конвертація валют"
CANCEL_BUTTON = "Скасувати"

CHOOSING_CURRENCY, TYPING_AMOUNT = range(2)

MAIN_MENU = ReplyKeyboardMarkup([[RATES_BUTTON, CONVERT_BUTTON]], resize_keyboard=True)
CURRENCY_MENU = ReplyKeyboardMarkup([list(CURRENCIES), [CANCEL_BUTTON]], resize_keyboard=True)
CANCEL_MENU = ReplyKeyboardMarkup([[CANCEL_BUTTON]], resize_keyboard=True)

UNAVAILABLE = "Не вдалося отримати курс НБУ. Спробуйте трохи пізніше."

cache = RatesCache()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Оберіть дію, будь ласка", reply_markup=MAIN_MENU)
    return ConversationHandler.END


async def show_rates(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        rates, date = await cache.get()
    except RatesUnavailable:
        await update.message.reply_text(UNAVAILABLE, reply_markup=MAIN_MENU)
        return ConversationHandler.END
    lines = [f"{code}: {rates[code]:.4f} UAH" for code in CURRENCIES]
    text = f"Курс НБУ на {date}:\n" + "\n".join(lines)
    await update.message.reply_text(text, reply_markup=MAIN_MENU)
    return ConversationHandler.END


async def ask_currency(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Оберіть валюту", reply_markup=CURRENCY_MENU)
    return CHOOSING_CURRENCY


async def choose_currency(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text.strip().upper()
    if code not in CURRENCIES:
        await update.message.reply_text("Оберіть валюту з кнопок.", reply_markup=CURRENCY_MENU)
        return CHOOSING_CURRENCY
    context.user_data["currency"] = code
    await update.message.reply_text(f"Введіть кількість {code}:", reply_markup=CANCEL_MENU)
    return TYPING_AMOUNT


async def convert(update: Update, context: ContextTypes.DEFAULT_TYPE):
    amount = parse_amount(update.message.text)
    if amount is None:
        await update.message.reply_text(
            "Введіть додатне число", reply_markup=CANCEL_MENU
        )
        return TYPING_AMOUNT
    code = context.user_data["currency"]
    try:
        rates, date = await cache.get()
    except RatesUnavailable:
        await update.message.reply_text(UNAVAILABLE, reply_markup=MAIN_MENU)
        return ConversationHandler.END
    result = amount * rates[code]
    await update.message.reply_text(
        f"{amount:f} {code} = {result:.2f} UAH\n(курс НБУ на {date})", reply_markup=MAIN_MENU
    )
    return ConversationHandler.END


def build_conversation():
    rates_filter = filters.Text([RATES_BUTTON])
    convert_filter = filters.Text([CONVERT_BUTTON])
    cancel_filter = filters.Text([CANCEL_BUTTON])
    free_text = filters.TEXT & ~filters.COMMAND & ~rates_filter & ~convert_filter & ~cancel_filter

    return ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            MessageHandler(rates_filter, show_rates),
            MessageHandler(convert_filter, ask_currency),
        ],
        states={
            CHOOSING_CURRENCY: [MessageHandler(free_text, choose_currency)],
            TYPING_AMOUNT: [MessageHandler(free_text, convert)],
        },
        fallbacks=[
            CommandHandler(["start", "cancel"], start),
            MessageHandler(cancel_filter, start),
            MessageHandler(rates_filter, show_rates),
            MessageHandler(convert_filter, ask_currency),
        ],
        allow_reentry=True,
    )


def main():
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise SystemExit("Немає BOT_TOKEN. Створіть файл .env за зразком .env.example")

    logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO)
    # httpx пише в лог повні URL, а в URL Telegram API є токен
    logging.getLogger("httpx").setLevel(logging.WARNING)

    app = Application.builder().token(token).build()
    app.add_handler(build_conversation())
    # кнопка "Скасувати" або будь-який текст поза діалогом повертає в меню
    app.add_handler(MessageHandler(filters.TEXT, start))
    app.run_polling()


if __name__ == "__main__":
    main()
