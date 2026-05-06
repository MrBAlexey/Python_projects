import signal
import sys

def setup_signal_handler():
    """Регистрация обработчика Ctrl+C"""
    def signal_handler(sig, frame):
        print("\nПрерывание пользователем. Завершение...")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
