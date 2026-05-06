-- init_db.sql: Инициализация БД для TicTacToe
-- run/init_db.sql
CREATE USER tic_user WITH PASSWORD 'pass';
CREATE DATABASE tictactoe OWNER tic_user;
GRANT ALL PRIVILEGES ON DATABASE tictactoe TO tic_user;

\q


