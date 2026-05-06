"""UI функции"""
import time
from typing import Dict
from prettytable import PrettyTable

# Импорты моделей
from models.status import Status
from models.student import Student
from models.examiner import Examiner

CLEAR_SCREEN = '\x1b[2J\x1b[H'

def _print_status(simulator):
    """ExamSimulator._print_status"""
    # Атомарный снимок
    with simulator.lock:
        students_copy = dict(simulator.students)
        examiners_copy = dict(simulator.examiners)
    
    queue_size = simulator.students_queue.qsize()
    
    print(CLEAR_SCREEN, end='', flush=True)
    
    # === ТАБЛИЦА СТУДЕНТОВ ===
    students_table = PrettyTable()
    students_table.field_names = ["Студент", "Статус"]
    students_table.align = "l"
    students_table.max_width = 12
       
    for name, student in sorted(students_copy.items()):
        students_table.add_row([name[:10], student.status.value])

    print(students_table)
    print()

    # Экзаменаторы - теперь увидим work_time!
    examiners_table = PrettyTable()
    examiners_table.field_names = ["Экзаменатор", "Текущий студент", "Всего студентов", "Завалил", "Время работы"]
    examiners_table.align = "l"
    examiners_table.max_width = 16
    
    for examiner_name in sorted(examiners_copy):
        examiner = examiners_copy[examiner_name]
        curr_student = examiner.current_student or "-"
        examiners_table.add_row([
            examiner_name[:11],
            curr_student[:14],
            examiner.total_students,
            examiner.failed_students,
            f"{examiner.work_time:.2f}"
        ])
    
    print(examiners_table)
    print()
    
    elapsed = time.time() - simulator.start_time
    print(f"Осталось в очереди: {queue_size}")
    print(f"Время с момента начала экзамена: {elapsed:.2f}c")

"""ExamSimulator._print_final: Финальный отчет"""
def _print_final(simulator):
    print(CLEAR_SCREEN, end='', flush=True)
    
    with simulator.lock:
        students_copy = dict(simulator.students)
        examiners_copy = dict(simulator.examiners)
    
    # === ФИНАЛЬНАЯ ТАБЛИЦА СТУДЕНТОВ ===
    students_table = PrettyTable()
    students_table.field_names = ["Студент", "Статус"]
    students_table.align = "l"
    students_table.max_width = 12
        
    passed = [s for s in simulator.students.values() if s.status == Status.PASSED]
    failed = [s for s in simulator.students.values() if s.status == Status.FAILED]
    
    # Сортировка: passed по exam_time, failed по finish_time
    passed.sort(key=lambda s: getattr(s, 'exam_time', float('inf')))
    failed.sort(key=lambda s: getattr(s, 'finish_time', float('inf')))
    
    for student in passed + failed:
        students_table.add_row([student.name[:10], student.status.value])

    print(students_table)
    print()
    
    # === ФИНАЛЬНАЯ ТАБЛИЦА ЭКЗАМЕНАТОРОВ ===
    examiners_table = PrettyTable()
    examiners_table.field_names = ["Экзаменатор", "Всего студентов", "Завалил", "Время работы"]
    examiners_table.align = "l"
    examiners_table.max_width = 16
    
    for examiner_name in sorted(examiners_copy):
        examiner = examiners_copy[examiner_name]
        examiners_table.add_row([
            examiner_name[:11],
            examiner.total_students,
            examiner.failed_students,
            f"{examiner.work_time:.2f}"
        ])
    
    print(examiners_table)
    print()

    # === СТАТИСТИКА ===
    total_time = time.time() - simulator.start_time
    print(f"Время с момента начала экзамена и до момента и его завершения: {total_time:.2f}с")
    
    # Лучшие студенты (самые быстрые)
    passed_students = [(pas_stud.name, getattr(pas_stud, 'exam_time', float('inf'))) for pas_stud in passed]
    if passed_students:
        fastest_time = min(stud_time[1] for stud_time in passed_students)
        best_students = [name for name, stud_time in passed_students if abs(stud_time - fastest_time) < 0.1]
        print(f"Имена лучших студентов: {', '.join(sorted(best_students))}")

    # Лучшие экзаменаторы (мин. % провалов)
    best_examiners = []
    min_fail_rate = float('inf')
    for examiner in simulator.examiners.values():
        if examiner.total_students > 0:
            fail_rate = examiner.failed_students / examiner.total_students
            if fail_rate < min_fail_rate:
                min_fail_rate = fail_rate
                best_examiners = [examiner.name]
            elif abs(fail_rate - min_fail_rate) < 0.01:
                best_examiners.append(examiner.name)

    if best_examiners: 
            print(f"Имена лучших экзаменаторов: {', '.join(sorted(best_examiners))}")
    
    # Студенты на отчисление (первые провалившие)
    if failed:
        # самый быстрый из проваливших будет исключён
        first_fail_time = min(getattr(fail_stdnt, 'finish_time', 0) for fail_stdnt in failed)
        #Находит проваливших студентов, которые ПРОВАЛИЛИСЬ ОДИНАКОВО БЫСТРО (разница < 0.1 сек):
        to_expell = [fail_stdnts.name for fail_stdnts in failed if abs(getattr(fail_stdnts, 'finish_time', 0) - first_fail_time) < 0.1]
        print(f"Имена студентов, которых после экзамена отчислят: {', '.join(to_expell)}")
    
    # Лучшие вопросы
    if hasattr(simulator, 'question_stats') and simulator.question_stats:
        best_count = max(simulator.question_stats.values())
        best_questions = [q for q, count in simulator.question_stats.items() 
                         if count == best_count]
        print(f"Лучшие вопросы: {', '.join(best_questions)}")
    
    # Итог экзамена
    success_rate = len(passed) / len(simulator.students)
    result = "удался" if success_rate > 0.5 else "не удался"
    print(f"Вывод: экзамен {result}")
