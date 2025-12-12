from enum import Enum, auto

class State(Enum):
    MAIN_MENU = auto()
    TASK1_INPUT = auto()
    TASK2_INPUT = auto()
    TASK4_INPUT_A = auto()
    TASK4_INPUT_B = auto()
    TASK4_INPUT_OP = auto()
    SUBSCRIBE = auto()
    UNSUBSCRIBE = auto()