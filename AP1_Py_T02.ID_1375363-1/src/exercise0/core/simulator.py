"""ExamSimulator: Главная логика симуляции экзамена"""
import threading
import queue
import time
import random
import math
import os
from typing import Dict, List, Optional
from pathlib import Path

# Импорты моделей
from models.status import Status
from models.student import Student
from models.examiner import Examiner
from models.answer import Answer

# Импорты утилит
from utils.probabilities import golden_ratio_prob
from utils.ui import _print_status, _print_final

class ExamSimulator:
    """ExamSimulator: Основной класс симулятора экзамена"""
    
    def __init__(self):
        self.students_queue = queue.Queue()
        self.students: Dict[str, Student] = {}
        self.examiners: Dict[str, Examiner] = {}
        self.questions: List[str] = []
        self.start_time = None  # Устанавливается в run()
        self.running = True
        self.question_stats: Dict[str, int] = {}
        self.lock = threading.Lock()
        self.exam_finished = threading.Event()
        self.console_thread = None
    
    def load_data(self):
        """Загрузка данных из input/"""
        print("Загрузка данных...")
        
        input_dir = Path("input")
        for filename in ["examiners.txt", "students.txt", "questions.txt"]:
            if not (input_dir / filename).exists():
                raise FileNotFoundError(f"input/{filename} не найден")
        
        # Экзаменаторы
        with open(input_dir / "examiners.txt", 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                parts = line.strip().split()
                if len(parts) != 2: continue
                name, gender = parts
                self.examiners[name] = Examiner(name, gender)
        
        # Студенты
        with open(input_dir / "students.txt", 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                parts = line.strip().split()
                if len(parts) != 2: continue
                name, gender = parts
                student = Student(name, gender)
                self.students[name] = student
                self.students_queue.put(name)
        
        # Вопросы
        with open(input_dir / "questions.txt", 'r', encoding='utf-8') as f:
            self.questions = [line.strip() for line in f if line.strip()]
        
        print(f"{len(self.examiners)} экзам., {len(self.students)} студ., {len(self.questions)} вопр.\n")
    
    def student_answer(self, question: str, gender: str) -> List[str]:
        """Ответ студента по золотому сечению"""
        words = question.split()
        if not words: return []
        
        probs = golden_ratio_prob(len(words))
        if gender == 'Ж': probs = probs[::-1]
        idx = random.choices(range(len(words)), weights=probs)[0]
        return [words[idx]]
    
    def examiner_correct_answers(self, question: str, examiner_gender: str) -> List[str]:
        """Верные ответы экзаменатора (по ТЗ)"""
        words = question.split()
        if not words: return []
        
        # Экзаменатор тоже по золотому сечению
        probs = golden_ratio_prob(len(words))
        if examiner_gender == 'Ж': probs = probs[::-1]
        
        correct = set()
        attempts = 0
        while (len(correct) < len(words) and 
               random.random() < 1/3 and attempts < 10):
            idx = random.choices(range(len(words)), weights=probs)[0]
            correct.add(words[idx])
            attempts += 1
        
        return list(correct) or [random.choice(words)]
    
    def evaluate_exam(self, answers: List[Answer]) -> bool:
        """Оценка по настроению экзаменатора"""
        correct_count = sum(len(set(a.student_words) & set(a.correct_words)) for a in answers)
        total_words = sum(len(a.student_words) for a in answers)
        
        mood = random.choices(['bad', 'good', 'neutral'], 
                             weights=[1/8, 1/4, 5/8])[0]
        
        if mood == 'bad': return False
        if mood == 'good': return True
        return correct_count > (total_words - correct_count)
    
    def exam_duration(self, examiner_name: str) -> float:
        """Время экзамена"""
        name_len = len(examiner_name)
        return random.uniform(name_len - 1, name_len + 1)
    
    def run_examiner(self, examiner_name: str):
        """Работа экзаменатора"""
        examiner = self.examiners[examiner_name]
        print(f"{examiner_name} начал работу\n")
        
        while self.running:
            # 1. Атомарно берем студента
            student = None
            student_name = None
            with self.lock:
                try:
                    student_name = self.students_queue.get_nowait()
                    examiner.current_student = student_name
                    student = self.students[student_name]
                except queue.Empty:
                    examiner.current_student = None
                    break
            
            if not student: break
            
            print(f" {examiner_name} ← {student_name}")
            
            # 2. Проверяем обед
            if (time.time() - self.start_time >= 30 and 
                not getattr(examiner, 'is_lunching', False)):
                print(f"{examiner_name} уходит на обед")
                time.sleep(random.uniform(12, 18))
                continue
            
            # 3. Счетчик студентов (под lock)
            with self.lock:
                examiner.total_students += 1
            
            # 4. 3 вопроса (быстро)
            exam_answers = []
            for _ in range(3):
                question = random.choice(self.questions)
                student_ans = self.student_answer(question, student.gender)
                correct_ans = self.examiner_correct_answers(question, examiner.gender)
                exam_answers.append(Answer(student_ans, correct_ans))
                
                # Статистика вопросов (под lock)
                with self.lock:
                    self.question_stats[question] = self.question_stats.get(question, 0) + \
                        (1 if len(set(student_ans) & set(correct_ans)) > 0 else 0)
            
            # 5. Оценка
            passed = self.evaluate_exam(exam_answers)
            
            # 6. Время экзамена
            duration = self.exam_duration(examiner_name)
            time.sleep(duration)
            
            # 7. Результат (под lock)
            with self.lock:
                student.status = Status.PASSED if passed else Status.FAILED
                student.exam_time = duration
                student.finish_time = time.time()
                
                if not passed:
                    examiner.failed_students += 1
                
                examiner.current_student = None
                examiner.work_time += duration
                
                print(f"{student_name} {student.status.value} ({duration:.1f}с)")
            
            time.sleep(0.1)
    
    def _console_updater(self):
        """Фоновое обновление UI"""
        try:
            while not self.exam_finished.is_set():
                _print_status(self)
                time.sleep(0.5)
            _print_final(self)
        except KeyboardInterrupt:
            self.running = False
            self.exam_finished.set()
    
    def run(self):
        """Главный цикл симуляции"""
        try:
            self.start_time = time.time()  # ← Фиксируем время старта
            self.load_data()
            
            # Запуск потоков экзаменаторов
            examiner_threads = []
            for examiner_name in self.examiners:
                t = threading.Thread(target=self.run_examiner, args=(examiner_name,), daemon=True)
                t.start()
                examiner_threads.append(t)
            
            # Запуск UI
            self.console_thread = threading.Thread(target=self._console_updater, daemon=True)
            self.console_thread.start()
            
            # Ожидание завершения
            while (self.students_queue.qsize() > 0 or 
                   any(e.current_student is not None for e in self.examiners.values())):
                time.sleep(0.1)
            
            self.running = False
            self.exam_finished.set()
            
            # Ожидание завершения потоков
            for t in examiner_threads:
                t.join(timeout=2.0)
            self.console_thread.join(timeout=2.0)
            
        except FileNotFoundError as e:
            print(f"{e}")
            print("Создайте папку input/ с файлами examiners.txt, students.txt, questions.txt")
        except KeyboardInterrupt:
            print("\nОстановлено пользователем")
            self.running = False
            self.exam_finished.set()
