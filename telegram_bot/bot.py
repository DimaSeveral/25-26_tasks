import logging
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, CommandHandler
from telegram.ext import ContextTypes
from handlers import subscribe_handler

# Импорты обработчиков
from handlers import (
    start_handler,
    main_menu_handler,
    task1_input_handler,
    task2_input_handler,
    task4_input_a_handler,
    task4_input_b_handler,
    task4_input_op_handler,
    subscribe_handler,
)
from fsm_states import State

# Логирование
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# В bot.py или handlers.py (если импортируешь)
async def message_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state_name = context.user_data.get("state", State.MAIN_MENU.name)
    
    # Отображение состояния → обработчик
    handlers_map = {
        State.MAIN_MENU.name: main_menu_handler,
        State.SUBSCRIBE.name: subscribe_handler,
        State.TASK1_INPUT.name: task1_input_handler,
        State.TASK2_INPUT.name: task2_input_handler,
        State.TASK4_INPUT_A.name: task4_input_a_handler,
        State.TASK4_INPUT_B.name: task4_input_b_handler,
        State.TASK4_INPUT_OP.name: task4_input_op_handler,
    }

    handler = handlers_map.get(state_name)
    if handler:
        await handler(update, context)
    else:
        await update.message.reply_text("Неизвестное состояние. Отправьте /start.")
        context.user_data["state"] = State.MAIN_MENU.name
def main():
    TOKEN = "8217417040:AAERkyu53aK8yAt1AnPAeFNn4BILSpaAqM0" 

    # Убираем await и asyncio.run — используем СИНХРОННЫЙ запуск
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_router))

    logger.info("Бот запущен...")
    # run_polling() сам управляет циклом — НЕ НАДО оборачивать в async/await!
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main() 