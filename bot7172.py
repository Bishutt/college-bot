from telegram import Update, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# 🔧 Конфіг
ADMIN_ID = 242394892348   # ID адміна
TOKEN = "984984082348234234"

# 📌 Глобальні змінні станів
user_feedback_mode = {}
admin_message_mode = {}
schedule_edit_mode = {}   # чи редагує адмін розклад
schedule_text = "📅 Розклад ще не доданий."

# 📋 Клавіатура
keyboard = [
    ["ℹ Інфо", "📷 Фото"],
    ["💬 Привітати мене", "✉ Написати адміну"],
    ["📅 Розклад"]
]
reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


# ▶ Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт! Я бот для коледжу 🎓",
        reply_markup=reply_markup
    )


# 📩 Обробка текстових повідомлень
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global schedule_text
    user_id = update.message.from_user.id
    text = update.message.text
    text_lower = text.lower()

    # ✉ Повідомлення адміну
    if text == "✉ Написати адміну":
        admin_message_mode[user_id] = True
        await update.message.reply_text("✍️ Напиши повідомлення адміну:")
        return

    if admin_message_mode.get(user_id):
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"📩 Повідомлення від @{update.message.from_user.username or 'невідомо'} (ID: {user_id}):\n{text}"
        )
        await update.message.reply_text("✅ Повідомлення надіслано адміну.")
        admin_message_mode[user_id] = False
        return

    # ✍️ Фідбек
    if user_feedback_mode.get(user_id):
        with open("feedback.txt", "a", encoding="utf-8") as f:
            f.write(f"{text}\n")
        await update.message.reply_text("✅ Дякую! Ваш фідбек збережено.")
        user_feedback_mode[user_id] = False
        return

    # 📝 Редагування розкладу (для адміна)
    if schedule_edit_mode.get(user_id):
        schedule_text = text
        await update.message.reply_text("✅ Розклад оновлено.")
        schedule_edit_mode[user_id] = False
        return

    # 🔍 Логіка кнопок
    if "інфо" in text_lower:
        await update.message.reply_text("Я допомагаю з навчанням і можу надати корисну інформацію 📚")

    elif "фото" in text_lower:
        await update.message.reply_photo(
            photo="https://upload.wikimedia.org/wikipedia/commons/thumb/3/3f/Fronalpstock_big.jpg/800px-Fronalpstock_big.jpg",
            caption="Ось приклад фото 📷"
        )

    elif "привіт" in text_lower:
        await update.message.reply_text("Вітаю! 🌾 Гарного настрою!")

    elif "розклад" in text_lower:
        await update.message.reply_text(schedule_text)

    else:
        await update.message.reply_text(f"Ти написав: {text}")


# 📎 Команда /links
async def links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🌐 Сайт коледжу", url="https://example.com")],
        [InlineKeyboardButton("📅 Події", callback_data="events")],
        [InlineKeyboardButton("💬 Анонімний фідбек", callback_data="feedback")]
    ]
    await update.message.reply_text(
        "Оберіть, що вас цікавить:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# 🔘 Обробка inline-кнопок
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "events":
        await query.edit_message_text("📅 Найближчі події: День відкритих дверей, Турнір з волейболу…")
    elif query.data == "feedback":
        await query.edit_message_text("✍ Напишіть свою пропозицію, і я збережу її анонімно.")
        user_feedback_mode[query.from_user.id] = True


# 📋 Команда /show_feedback (тільки для адміна)
async def show_feedback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_id != ADMIN_ID:
        await update.message.reply_text("⛔ Ця команда доступна лише адміністратору.")
        return

    try:
        with open("feedback.txt", "r", encoding="utf-8") as f:
            feedbacks = f.readlines()
        if not feedbacks:
            await update.message.reply_text("📭 Фідбеків поки немає.")
        else:
            text = "📋 Отримані фідбеки:\n\n" + "".join(f"- {fb.strip()}\n" for fb in feedbacks)
            await update.message.reply_text(text)
    except FileNotFoundError:
        await update.message.reply_text("📁 Файл фідбеку ще не створено.")


# 📋 Команда /edit_schedule (тільки для адміна)
async def edit_schedule(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if user_id != ADMIN_ID:
        await update.message.reply_text("⛔ Ця команда доступна лише адміністратору.")
        return

    schedule_edit_mode[user_id] = True
    await update.message.reply_text("✍️ Введіть новий розклад:")


# 🚀 Запуск бота
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("links", links))
app.add_handler(CommandHandler("show_feedback", show_feedback))
app.add_handler(CommandHandler("edit_schedule", edit_schedule))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
app.add_handler(CallbackQueryHandler(button_handler))

print("🤖 Бот запущений. Натисни Ctrl+C для зупинки.")
app.run_polling()
