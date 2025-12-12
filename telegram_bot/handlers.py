import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ContextTypes
from fsm_states import State
from messages import MENUS, TASK1, TASK2, TASK4, TELEGRAM
from tasks_wrapper import run_task

logger = logging.getLogger(__name__)

# Кнопки
UNSUB_MENU_MARKUP = ReplyKeyboardMarkup([
    [KeyboardButton("🔔 Подписаться на уведомления")],
], resize_keyboard=True)

SUB_MENU_MARKUP = ReplyKeyboardMarkup([
    [KeyboardButton("🔢 Задание 1: Уникальные слова")],
    [KeyboardButton("📏 Задание 2: Самое длинное слово")],
    [KeyboardButton("🧮 Задание 4: Большие числа")],
    [KeyboardButton("🔕 Отписаться")],
    [KeyboardButton("🚪 Выйти")]
], resize_keyboard=True)

# ──────────────── ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ────────────────
def is_subscribed(context: ContextTypes.DEFAULT_TYPE) -> bool:
    return context.user_data.get("subscribed", False)

async def require_subscription(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Если не подписан — отправить в меню подписки"""
    if not is_subscribed(context):
        await update.message.reply_text(
            "Требуется подписка для использования бота.",
            reply_markup=UNSUB_MENU_MARKUP
        )
        context.user_data["state"] = State.SUBSCRIBE.name
        return False
    return True

# ──────────────── НАЧАЛО: /start ────────────────
async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    context.user_data.setdefault("subscribed", False)
    
    if is_subscribed(context):
        await update.message.reply_text(
            TELEGRAM["start"].format(user.first_name),
            reply_markup=SUB_MENU_MARKUP
        )
        context.user_data["state"] = State.MAIN_MENU.name
    else:
        await update.message.reply_text(
            f"Привет, {user.first_name}! 👋\n"
            "Чтобы использовать бота, необходимо подписаться.",
            reply_markup=UNSUB_MENU_MARKUP
        )
        context.user_data["state"] = State.SUBSCRIBE.name

# ──────────────── ГЛАВНОЕ МЕНЮ (только для подписанных) ────────────────
async def main_menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Проверка подписки (должна быть, но на всякий случай)
    if not await require_subscription(update, context):
        return

    text = update.message.text.strip()
    if "Задание 1" in text:
        await update.message.reply_text(TELEGRAM["task1_prompt"])
        context.user_data["state"] = State.TASK1_INPUT.name
    elif "Задание 2" in text:
        await update.message.reply_text(TELEGRAM["task2_prompt"])
        context.user_data["state"] = State.TASK2_INPUT.name
    elif "Задание 4" in text:
        await update.message.reply_text(TELEGRAM["task4_prompt_a"])
        context.user_data["state"] = State.TASK4_INPUT_A.name
    elif "Отписаться" in text:
        context.user_data["subscribed"] = False
        await update.message.reply_text(TELEGRAM["subscription_off"])
        await update.message.reply_text(
            "Вы отписались. Некоторые функции недоступны.",
            reply_markup=UNSUB_MENU_MARKUP
        )
        context.user_data["state"] = State.SUBSCRIBE.name
    elif "Выйти" in text:
        await update.message.reply_text("До свидания! Чтобы вернуться — отправьте /start.")
        context.user_data.clear()
    else:
        await update.message.reply_text(TELEGRAM["invalid_input"], reply_markup=SUB_MENU_MARKUP)

# ──────────────── СОСТОЯНИЕ: SUBSCRIBE (неподписанные) ────────────────
async def subscribe_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if "Подписаться" in text:
        context.user_data["subscribed"] = True
        await update.message.reply_text(TELEGRAM["subscription_on"])
        await update.message.reply_text(
            "Теперь у вас полный доступ к функционалу!",
            reply_markup=SUB_MENU_MARKUP
        )
        context.user_data["state"] = State.MAIN_MENU.name
    else:
        await update.message.reply_text(
            "Нажмите кнопку, чтобы подписаться.",
            reply_markup=UNSUB_MENU_MARKUP
        )

# ──────────────── ЗАДАЧА 1: ввод текста ────────────────
async def task1_input_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_subscription(update, context):
        return

    text = update.message.text
    if not text.strip():
        await update.message.reply_text(TASK1["empty_input"])
    else:
        response = run_task("task1", {"text": text})
        if response["status"] == "success":
            result = response["result"]
            msg = TASK1["result"].format(", ".join(result)) if result else TASK1["no_unique"]
            await update.message.reply_text(msg)
        else:
            await update.message.reply_text(TELEGRAM["error"].format(response["message"]))
    
    await update.message.reply_text(TELEGRAM["back_to_menu"], reply_markup=SUB_MENU_MARKUP)
    context.user_data["state"] = State.MAIN_MENU.name

# ──────────────── ЗАДАЧА 2: ввод текста ────────────────
async def task2_input_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_subscription(update, context):
        return

    text = update.message.text
    if not text.strip():
        await update.message.reply_text(TASK2["empty_input"])
    else:
        response = run_task("task2", {"text": text})
        if response["status"] == "success":
            words = response["result"]["words"]
            length = response["result"]["length"]
            msg = TASK2["result"].format(", ".join(words), length) if words else TASK2["no_words"]
            await update.message.reply_text(msg)
        else:
            await update.message.reply_text(TELEGRAM["error"].format(response["message"]))
    
    await update.message.reply_text(TELEGRAM["back_to_menu"], reply_markup=SUB_MENU_MARKUP)
    context.user_data["state"] = State.MAIN_MENU.name

# ──────────────── ЗАДАЧА 4: ввод A ────────────────
async def task4_input_a_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_subscription(update, context):
        return

    try:
        a = list(map(int, update.message.text.strip().split()))
        context.user_data["task4_a"] = a
        await update.message.reply_text(TELEGRAM["task4_prompt_b"])
        context.user_data["state"] = State.TASK4_INPUT_B.name
    except ValueError:
        await update.message.reply_text(TASK4["error_input"].format("Некорректные цифры"))
        await update.message.reply_text(TELEGRAM["back_to_menu"], reply_markup=SUB_MENU_MARKUP)
        context.user_data["state"] = State.MAIN_MENU.name

# ──────────────── ЗАДАЧА 4: ввод B ────────────────
async def task4_input_b_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_subscription(update, context):
        return

    try:
        b = list(map(int, update.message.text.strip().split()))
        context.user_data["task4_b"] = b
        await update.message.reply_text(TELEGRAM["task4_prompt_op"])
        context.user_data["state"] = State.TASK4_INPUT_OP.name
    except ValueError:
        await update.message.reply_text(TASK4["error_input"].format("Некорректные цифры"))
        await update.message.reply_text(TELEGRAM["back_to_menu"], reply_markup=SUB_MENU_MARKUP)
        context.user_data["state"] = State.MAIN_MENU.name

# ──────────────── ЗАДАЧА 4: выбор операции ────────────────
async def task4_input_op_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await require_subscription(update, context):
        return

    op = update.message.text.strip().lower()
    if op not in ('add', 'sub'):
        await update.message.reply_text(TASK4["invalid_op"])
        await update.message.reply_text(TELEGRAM["back_to_menu"], reply_markup=SUB_MENU_MARKUP)
        context.user_data["state"] = State.MAIN_MENU.name
        return

    context.user_data["task4_op"] = op
    a = context.user_data["task4_a"]
    b = context.user_data["task4_b"]
    response = run_task("task4", {"a": a, "b": b, "op": op})
    if response["status"] == "success":
        await update.message.reply_text(TELEGRAM["task_result"].format(response["result"]))
    else:
        await update.message.reply_text(TELEGRAM["error"].format(response["message"]))
    
    await update.message.reply_text(TELEGRAM["back_to_menu"], reply_markup=SUB_MENU_MARKUP)
    context.user_data["state"] = State.MAIN_MENU.name