#!/usr/bin/env python3
"""main: Точка входа программы"""
from core.simulator import ExamSimulator

def main():
    """Главная функция"""
    sim = ExamSimulator()
    sim.run()
    

if __name__ == "__main__":
    main()
