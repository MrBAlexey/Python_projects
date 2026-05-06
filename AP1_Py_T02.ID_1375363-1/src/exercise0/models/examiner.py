"""Examiner: Структура экзаменатора"""
from typing import Optional
from dataclasses import dataclass

@dataclass
class Examiner:
    """Данные экзаменатора"""
    name: str                    # Имя
    gender: str                  # М/Ж
    current_student: Optional[str] = None  # Текущий студент
    total_students: int = 0      # Всего студентов
    failed_students: int = 0     # Проваливших
    work_time: float = 0.0       # Время работы
    is_lunching: bool = False    # На обеде
    lunch_start: float = 0.0     # Начало обеда
