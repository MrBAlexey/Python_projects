"""Student: Структура студента"""
from typing import Optional
from .status import Status
from dataclasses import dataclass

@dataclass
class Student:
    """Данные студента"""
    name: str                    # Имя
    gender: str                  # М/Ж
    exam_time: float = float('inf')     # Время экзамена
    status: Status = Status.QUEUE       # Статус
    finish_time: float = float('inf')   # Время финиша
