"""Answer: Ответ на вопрос"""
from typing import List
from dataclasses import dataclass

@dataclass
class Answer:
    """Ответ студента"""
    student_words: List[str]     # Ответ студента
    correct_words: List[str]     # Правильный ответ
