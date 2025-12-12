from tasks.task1_logic import find_unique_words
from tasks.task2_logic import find_longest_word
from tasks.task4_logic import process_big_numbers
from exceptions import AppException
import logging

logger = logging.getLogger(__name__)

def run_task(task: str, params: dict):
    try:
        if task == "task1":
            result = find_unique_words(params.get("text", ""))
            return {"status": "success", "result": result}
        elif task == "task2":
            words, length = find_longest_word(params.get("text", ""))
            return {"status": "success", "result": {"words": words, "length": length}}
        elif task == "task4":
            a = params.get("a", [])
            b = params.get("b", [])
            op = params.get("op", "")
            result = process_big_numbers(a, b, op)
            return {"status": "success", "result": result}
        else:
            return {"status": "error", "message": "Неизвестная задача"}
    except AppException as e:
        logger.warning(f"AppException in task {task}: {e}")
        return {"status": "error", "message": str(e)}
    except Exception as e:
        logger.error(f"Unexpected error in task {task}: {e}")
        return {"status": "error", "message": "Внутренняя ошибка сервера"}