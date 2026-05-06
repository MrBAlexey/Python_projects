#!/bin/bash
# LINUX_run_project.sh — TicTacToe для Linux (PostgreSQL)

set -e
reset

# 1. Очистка
deactivate 2>/dev/null || true
# sudo -u postgres dropdb tictactoe --if-exists
# sudo -u postgres dropuser tic_user --if-exists
rm -rf .venv __pycache__ */__pycache__ */*/__pycache__ */*/*/__pycache__ instance/ .env =3.1.0

# 2. Установка
echo "Установка..."
sudo apt update -y
sudo apt upgrade -y
sudo apt install postgresql postgresql-contrib -y
sudo apt install -y python3 python3-venv python3-pip python3-dev gcc

# 3. Виртуальное окружение
echo "Виртуальное окружение..."
python3 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install -r run/requirements.txt

# 3 Запуск postgreSQL
echo "start postgreSQL"
sudo service postgresql start
 
# 4. Проверка запуска PostgreSQL
echo "Проверка PostgreSQL..."
if ! pg_isready -q; then
    echo "PostgreSQL не запущен! sudo systemctl start postgresql"
    exit 1
fi

# 5. Создание БД (1 РАЗ!)
echo "Создание БД..."
sudo -u postgres psql -d postgres -f run/init_db.sql || echo "БД уже существует"

# 6. Создание .env для PostgreSQL
echo ".env PostgreSQL..."
cat > .env << EOF
DATABASE_URL=postgresql://tic_user:pass@localhost:5432/tictactoe
EOF

# 7. Проверка подключения
echo "Тест подключения..."
psql "postgresql://tic_user:pass@localhost:5432/tictactoe" -c "\dt" >/dev/null 2>&1 || echo "Таблицы создаст db.create_all()"

echo "Запуск сервера..."
python main.py

# 8. Очистка
echo -e "\nОчистка!"
deactivate
rm -rf .venv __pycache__ */__pycache__ */*/__pycache__ */*/*/__pycache__ instance/ .env =3.1.0
sudo -u postgres dropdb tictactoe --if-exists
sudo -u postgres dropuser tic_user --if-exists
echo -e "\nГотово, спасибо за игру!"
