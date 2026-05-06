0. ==Регистрация==

curl -X POST http://localhost:5000/signup \
-H "Content-Type: application/json" \
-d '{"login":"player1","password":"123"}'

curl -X POST http://localhost:5000/signup \
-H "Content-Type: application/json" \
-d '{"login":"player2","password":"123"}'

1. ==ЛОГИН==

curl -X POST http://localhost:5000/login \
-u player1:123

curl -X POST http://localhost:5000/login \
-u player2:123  

2. ==Получение данных об игроке==

curl -X GET http://localhost:5000/user/YOUR-UUID-HERE -u player1:123

3. ==Player1 СОЗДАЕТ МАТЧ==

curl -X POST http://localhost:5000/match \
-u player1:123

4. ==Player2 НАХОДИТ МАТЧ==

curl -X GET http://localhost:5000/matches \
-u player2:123

5. ==Player2 ПРИСОЕДИНЯЕТСЯ==

curl -X POST http://localhost:5000/match/ВСТАВЬ_MATCH_ID/join \
-u player2:123

6. ==ПОЛНАЯ ИГРА (3 хода → ПОБЕДА!)==
# Player1: X центр [1][1]

curl -X POST "http://localhost:5000/match/ТВОЙ_MATCH_ID/turn" \
  -u player1:123 -H "Content-Type: application/json" \
  -d '{"field": [[0,0,0],[0,1,0],[0,0,0]]}'


# Player2:
curl -X POST "http://localhost:5000/match/ТВОЙ_MATCH_ID/turn" \
  -u player2:123 -H "Content-Type: application/json" \
  -d '{"field": [[-1,0,0],[0,1,0],[0,0,0]]}'


# Player1: 
curl -X POST "http://localhost:5000/match/ТВОЙ_MATCH_ID/turn" \
  -u player1:123 -H "Content-Type: application/json" \
  -d '{"field": [[-1,0,1],[0,1,0],[0,0,0]]}'

# Player2:
curl -X POST "http://localhost:5000/match/ТВОЙ_MATCH_ID/turn" \
  -u player2:123 -H "Content-Type: application/json" \
  -d '{"field": [[-1,0,1],[-1,1,0],[0,0,0]]}'

# Player1: 
curl -X POST "http://localhost:5000/match/ТВОЙ_MATCH_ID/turn" \
  -u player1:123 -H "Content-Type: application/json" \
  -d '{"field": [[-1,0,1],[-1,1,0],[0,0,1]]}'

# Player2: ПОБЕДА "-1"
curl -X POST "http://localhost:5000/match/ТВОЙ_MATCH_ID/turn" \
  -u player2:123 -H "Content-Type: application/json" \
  -d '{"field": [[-1,0,1],[-1,1,0],[-1,0,1]]}'

7. ==ИГРА с ИИ==
curl -X POST http://localhost:5000/match/ai -u player1:123

# Player1:
curl -X POST "http://localhost:5000/match/ТВОЙ_MATCH_ID/turn" \
  -u player1:123 -H "Content-Type: application/json" \
  -d '{"field": [[0,0,0],[0,1,0],[0,0,0]]}'
