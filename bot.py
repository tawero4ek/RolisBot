import subprocess

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    Update,
)
from telegram.ext import (
    Application,
    CallbackContext,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from database import (
    get_user_data,  # Предполагается, что функция get_user_data() доступна
)

# Глобальная переменная для хранения временных данных
user_sessions = {}


# Асинхронная функция обработки команды /start
async def start(update: Update, context: CallbackContext) -> None:
    # Инлайн-клавиатура для выбора действия
    inline_keyboard = [
        [InlineKeyboardButton("Ввоз контейнеров", callback_data="import_containers")],
        [InlineKeyboardButton("Вывоз контейнеров", callback_data="export_containers")],
    ]
    reply_markup_inline = InlineKeyboardMarkup(inline_keyboard)

    # Клавиатура для основного меню
    menu_keyboard = [[KeyboardButton("Меню")]]
    reply_markup_menu = ReplyKeyboardMarkup(
        menu_keyboard, resize_keyboard=True, one_time_keyboard=True
    )

    # Отправляем сообщение с инлайн-кнопками и клавиатурой "Меню"
    await update.message.reply_text(
        "Нажмите кнопку 'Меню', чтобы вернуться к основному меню.",
        reply_markup=reply_markup_menu,
    )
    await update.message.reply_text(
        "Выберите действие:", reply_markup=reply_markup_inline
    )


# Показать инлайн-клавиатуру выбора терминала
async def show_terminal_selection(query, context: CallbackContext) -> None:
    inline_keyboard = [
        [InlineKeyboardButton("ПТК", callback_data="1")],
        [InlineKeyboardButton("ЛП Янино", callback_data="2")],
        [InlineKeyboardButton("Моби Дик", callback_data="3")],
        [InlineKeyboardButton("НЕВА_МЕТАЛЛ", callback_data="4")],
        [InlineKeyboardButton("Логистика-Терминал", callback_data="5")],
        [InlineKeyboardButton("УЛКТ", callback_data="6")],
        [InlineKeyboardButton("МПК ЮГ-2", callback_data="7")],
        [InlineKeyboardButton("ПЕТРОЛЕСПОРТ", callback_data="8")],
        [InlineKeyboardButton("НУТЭП", callback_data="9")],
        [InlineKeyboardButton("РОЛИС-АВТО", callback_data="10")],
    ]
    reply_markup_inline = InlineKeyboardMarkup(inline_keyboard)

    await query.message.reply_text(
        "Выберите терминал:", reply_markup=reply_markup_inline
    )


# Показать инлайн-клавиатуру выбора времени
async def show_time_selection(query, context: CallbackContext) -> None:
    time_keyboard = [
        [InlineKeyboardButton("00:00 - 03:00", callback_data="00:00 - 03:00")],
        [InlineKeyboardButton("03:00 - 06:00", callback_data="03:00 - 06:00")],
        [InlineKeyboardButton("06:00 - 09:00", callback_data="06:00 - 09:00")],
        [InlineKeyboardButton("09:00 - 12:00", callback_data="09:00 - 12:00")],
        [InlineKeyboardButton("12:00 - 15:00", callback_data="12:00 - 15:00")],
        [InlineKeyboardButton("15:00 - 18:00", callback_data="15:00 - 18:00")],
        [InlineKeyboardButton("18:00 - 21:00", callback_data="18:00 - 21:00")],
        [InlineKeyboardButton("21:00 - 00:00", callback_data="21:00 - 00:00")],
    ]
    reply_markup_time = InlineKeyboardMarkup(time_keyboard)

    await query.message.reply_text("Выберите время:", reply_markup=reply_markup_time)


# Показать информацию для подтверждения
async def show_confirmation(update: Update, context: CallbackContext) -> None:
    user_id = update.effective_user.id
    session = user_sessions.get(user_id, {})

    terminal_names = {
        "1": "ПТК",
        "2": "ЛП Янино",
        "3": "Моби Дик",
        "4": "НЕВА_МЕТАЛЛ",
        "5": "Логистика-Терминал",
        "6": "УЛКТ",
        "7": "МПК ЮГ-2",
        "8": "ПЕТРОЛЕСПОРТ",
        "9": "НУТЭП",
        "10": "РОЛИС-АВТО",
    }

    selected_terminal = terminal_names.get(
        session.get("terminal"), "Неизвестный терминал"
    )
    selected_time = session.get("time", "Неизвестное время")
    last_name = session.get("last_name", "Не указана фамилия")

    confirm_keyboard = [
        [InlineKeyboardButton("Подтвердить", callback_data="confirm")],
        [InlineKeyboardButton("Отменить", callback_data="cancel")],
    ]
    reply_markup_confirm = InlineKeyboardMarkup(confirm_keyboard)

    confirmation_message = (
        f"Вы выбрали:\n\n"
        f"Терминал: {selected_terminal}\n"
        f"Время: {selected_time}\n"
        f"Фамилия: {last_name}\n\n"
        "Пожалуйста, подтвердите ваш выбор."
    )

    # Отправляем сообщение с информацией для подтверждения
    message = await update.message.reply_text(
        confirmation_message, reply_markup=reply_markup_confirm
    )
    user_sessions[user_id]["confirmation_message_id"] = message.message_id


# Обработка нажатий на кнопки
async def button(update: Update, context: CallbackContext) -> None:
    query = update.callback_query
    callback_data = query.data
    user_id = query.from_user.id

    terminal_names = {
        "1": "ПТК",
        "2": "ЛП Янино",
        "3": "Моби Дик",
        "4": "НЕВА_МЕТАЛЛ",
        "5": "Логистика-Терминал",
        "6": "УЛКТ",
        "7": "МПК ЮГ-2",
        "8": "ПЕТРОЛЕСПОРТ",
        "9": "НУТЭП",
        "10": "РОЛИС-АВТО",
    }

    if callback_data in terminal_names:
        selected_terminal = terminal_names.get(callback_data, "Неизвестный терминал")
        user_sessions[user_id] = {"terminal": callback_data}
        await query.answer()
        await query.edit_message_text(text=f"Вы выбрали: {selected_terminal}")
        await show_time_selection(query, context)
    elif callback_data == "export_containers":
        await query.answer()
        await query.edit_message_text(text="Вы выбрали действие: Вывоз контейнеров")
        await show_terminal_selection(query, context)
    elif callback_data == "import_containers":
        await query.answer()
        await query.edit_message_text(text="Вы выбрали действие: Ввоз контейнеров")
        await show_terminal_selection(query, context)
    elif callback_data in [
        "00:00 - 03:00",
        "03:00 - 06:00",
        "06:00 - 09:00",
        "09:00 - 12:00",
        "12:00 - 15:00",
        "15:00 - 18:00",
        "18:00 - 21:00",
        "21:00 - 00:00",
    ]:
        time_range = {
            "00:00 - 03:00": "00:00 - 03:00",
            "03:00 - 06:00": "03:00 - 06:00",
            "06:00 - 09:00": "06:00 - 09:00",
            "09:00 - 12:00": "09:00 - 12:00",
            "12:00 - 15:00": "12:00 - 15:00",
            "15:00 - 18:00": "15:00 - 18:00",
            "18:00 - 21:00": "18:00 - 21:00",
            "21:00 - 00:00": "21:00 - 00:00",
        }
        selected_time = time_range.get(callback_data, "Неизвестное время")
        user_sessions[user_id]["time"] = callback_data
        await query.answer()
        await query.edit_message_text(text=f"Вы выбрали время: {selected_time}")
        await query.message.reply_text("Введите вашу фамилию:")
    elif callback_data == "confirm":
        session = user_sessions.pop(user_id, {})
        terminal_names = {
            "1": "ПТК",
            "2": "ЛП Янино",
            "3": "Моби Дик",
            "4": "НЕВА_МЕТАЛЛ",
            "5": "Логистика-Терминал",
            "6": "УЛКТ",
            "7": "МПК ЮГ-2",
            "8": "ПЕТРОЛЕСПОРТ",
            "9": "НУТЭП",
            "10": "РОЛИС-АВТО",
        }

        selected_terminal = terminal_names.get(
            session.get("terminal"), "Неизвестный терминал"
        )
        selected_time = session.get("time", "Неизвестное время")
        last_name = session.get("last_name", "Не указана фамилия")

        confirmation_message = (
            f"Ваш выбор подтвержден.\n\n"
            f"Терминал: {selected_terminal}\n"
            f"Время: {selected_time}\n"
            f"Фамилия: {last_name}"
        )

        # Удаляем сообщение с подтверждением
        message_id = session.get("confirmation_message_id")
        if message_id:
            try:
                await query.message.chat.delete_message(message_id)
            except Exception as e:
                print(f"Ошибка при удалении сообщения: {e}")

        await query.message.reply_text(confirmation_message)

        # Запускаем Selenium скрипт
        subprocess.Popen(
            ["python", "fill_form.py", selected_terminal, selected_time, last_name]
        )
    elif callback_data == "cancel":
        session = user_sessions.pop(user_id, None)
        if session:
            # Удаляем сообщение с подтверждением
            message_id = session.get("confirmation_message_id")
            if message_id:
                try:
                    await query.message.chat.delete_message(message_id)
                except Exception as e:
                    print(f"Ошибка при удалении сообщения: {e}")

        await query.message.reply_text(
            "Процесс был отменён. Вы можете начать заново, используя коноку 'Меню'."
        )


# Асинхронная функция обработки текстовых сообщений
async def handle_message(update: Update, context: CallbackContext) -> None:
    user_id = update.effective_user.id
    text = update.message.text.strip()

    if text == "Меню":
        # Если в процессе ввода фамилии, сбрасываем состояние
        if user_id in user_sessions:
            user_sessions.pop(user_id, None)
        await start(update, context)
        return

    # Если сообщение - это фамилия пользователя
    if (
        user_id in user_sessions
        and "terminal" in user_sessions[user_id]
        and "time" in user_sessions[user_id]
    ):
        user_data = get_user_data(text)
        if user_data:
            user_sessions[user_id]["last_name"] = text
            await show_confirmation(update, context)
        else:
            await update.message.reply_text(
                "Фамилия не найдена в базе данных. Попробуйте еще раз."
            )
    else:
        # Обработка поиска пользователя по тексту
        user_data = get_user_data(text)
        if user_data:
            response = f"Найден пользователь: {user_data.first_name} {user_data.last_name}\nEmail: {user_data.email}\nТелефон: {user_data.phone}"
        else:
            response = "Пользователь не найден."
        await update.message.reply_text(response)


def main():
    # Создаем приложение и передаем ему токен вашего бота
    application = (
        Application.builder()
        .token("token")
        .build()
    )

    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))

    # Регистрируем обработчики нажатий на кнопки
    application.add_handler(CallbackQueryHandler(button))

    # Регистрируем обработчики текстовых сообщений
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    # Запускаем бота
    application.run_polling()


if __name__ == "__main__":
    main()
