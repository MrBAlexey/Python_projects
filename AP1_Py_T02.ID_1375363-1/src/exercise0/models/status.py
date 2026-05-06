"""Status: Перечисление статусов"""
from enum import Enum

class Status(Enum):
    """Статусы студентов"""
    QUEUE = "Очередь"
    PASSED = "Сдал"
    FAILED = "Провалил"
