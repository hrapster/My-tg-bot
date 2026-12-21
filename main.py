import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# — НАСТРОЙКИ —
TOKEN = os.getenv(“TELEGRAM_BOT_TOKEN”)          # 9025405457:AAHjxVt-QRgRnotxmsYyw_fE7W8Kijp2-u8
OWNER_CHAT_ID = int(os.getenv(“OWNER_CHAT_ID”))  # 8501429328

# — СОСТОЯНИЯ ОЖИДАНИЯ —
WAITING_QUESTION = 1
WAITING_REPORT = 2
WAITING_WRITE = 3

# — ГЛАВНОЕ МЕНЮ —
def main_menu():
    keyboard = [
        [InlineKeyboardButton(“❓ ЗАДАТЬ ВОПРОС”, callback_data=“ask_question”)],
        [InlineKeyboardButton(“📋 ДАТЬ ОТЧЕТ”, callback_data=“give_report”)],
    ]
    return InlineKeyboardMarkup(keyboard)

# — /start —
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        “👋 Привет! Я бот для связи с владельцем.\nВыберите действие:”,
        reply_markup=main_menu()
    )

# — КНОПКИ —
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == “ask_question”:
        # Показываем «Задавайте вопрос» и кнопку «Отправить»
        keyboard = [[InlineKeyboardButton(“📤 ОТПРАВИТЬ”, callback_data=“send_question”)]]
        await query.edit_message_text(
            “📝 Задавайте вопрос. Нажмите «Отправить», чтобы ввести его.”,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data == “send_question”:
        await query.edit_message_text(“✍️ Введите ваш вопрос:”)
        context.user_data[“state”] = WAITING_QUESTION

    elif query.data == “give_report”:
        await query.edit_message_text(“📄 Отправьте отчет по работе (текстом):”)
        context.user_data[“state”] = WAITING_REPORT

    elif query.data == “menu”:
        await query.edit_message_text(“🏠 Главное меню:”, reply_markup=main_menu())

# — ОБРАБОТКА ТЕКСТА (вопрос, отчет, /write) —
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state = context.user_data.get(“state”)
    text = update.message.text
    user = update.effective_user.username or update.effective_user.first_name

    if state == WAITING_QUESTION:
        await context.bot.send_message(
            chat_id=OWNER_CHAT_ID,
            text=f”❓ Вопрос от @{user}:\n{text}”
        )
        await update.message.reply_text(“✅ Ваш вопрос отправлен владельцу.”)
        context.user_data[“state”] = None

    elif state == WAITING_REPORT:
        await context.bot.send_message(
            chat_id=OWNER_CHAT_ID,
            text=f”📋 Отчет от @{user}:\n{text}”
        )
        await update.message.reply_text(“✅ Отчет отправлен. Спасибо!”)
        # Показываем кнопку «Меню» под сообщением
        keyboard = [[InlineKeyboardButton(“🏠 МЕНЮ”, callback_data=“menu”)]]
        await update.message.reply_text(
            “Нажмите «Меню» для возврата.”,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        context.user_data[“state”] = None

    elif state == WAITING_WRITE:
        await context.bot.send_message(
            chat_id=OWNER_CHAT_ID,
            text=f”✉️ Сообщение от @{user}:\n{text}”
        )
        await update.message.reply_text(“✅ Сообщение отправлено владельцу.”)
        context.user_data[“state”] = None

    else:
        await update.message.reply_text(
            “Используйте кнопки меню или команду /start.”,
            reply_markup=main_menu()
        )

# — /write —
async def write_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(“✍️ Напишите сообщение владельцу:”)
    context.user_data[“state”] = WAITING_WRITE

# — ЗАПУСК —
def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler(“start”, start))
    app.add_handler(CommandHandler(“write”, write_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.run_polling()

if name == “__main__”:
    main()
