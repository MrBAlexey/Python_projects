0. ==Регистрация==

curl -X POST http://localhost:5000/auth/signup \
-H "Content-Type: application/json" \
-d '{"login":"player1","password":"123"}'

curl -X POST http://localhost:5000/auth/signup \
-H "Content-Type: application/json" \
-d '{"login":"player2","password":"123"}'

1. ==ЛОГИН==

curl -X POST http://localhost:5000/auth/login \
-H "Content-Type: application/json" \
-d '{"login":"player1","password":"123"}'

curl -X POST http://localhost:5000/auth/login \
-H "Content-Type: application/json" \
-d '{"login":"player2","password":"123"}'

2. Обновить ВСЕ токены (/auth/refresh/token)

curl -X POST http://localhost:5000/auth/refresh/token \
-H "Content-Type: application/json" \
-d '{"refreshToken": "ВАШ_REFRESH_TOKEN"}'

2.1. ==Получение данных об игроке==

curl -X GET http://localhost:5000/auth/user -H "Authorization: Bearer ВАШ_TOKEN"

3. ==Создать матч (используйте accessToken)==

curl -X POST http://localhost:5000/match \
-H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"

4. ==Player2 НАХОДИТ МАТЧ==

curl -X GET http://localhost:5000/matches \
-H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE" \
-H "Content-Type: application/json"

5. ==Player2 ПРИСОЕДИНЯЕТСЯ==

curl -X POST http://localhost:5000/match/YOUR_MATCH_ID/join \
-H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE" \
-H "Content-Type: application/json"

6. ==ПОЛНАЯ ИГРА (3 хода → ПОБЕДА!)==

# Player1: X

curl -X POST http://localhost:5000/match/YOUR_MATCH_ID/turn \
-H "Authorization: Bearer $P1_ACCESS_TOKEN_HERE" \
-H "Content-Type: application/json" \
-d '{
  "field": [[1,0,0],[0,0,0],[0,0,0]]
}'


# Player2: O

curl -X POST http://localhost:5000/match/YOUR_MATCH_ID/turn \
-H "Authorization: Bearer $P2_ACCESS_TOKEN_HERE" \
-H "Content-Type: application/json" \
-d '{
  "field": [[1,0,0],[-1,0,0],[0,0,0]]
}'

...

7. ==ИГРА с ИИ==
curl -s -X POST "http://localhost:5000/match/ai" \
  -H "Authorization: Bearer $PLAYER1_TOKEN"

# Player1:
curl -X POST http://localhost:5000/match/82b72929-c3a5-413a-a9a0-a9d2f2750bbe/turn \
-H "Authorization: Bearer $PLAYER1_TOKEN" \
-H "Content-Type: application/json" \
-d '{
  "field": [[0,0,0],[0,1,0],[0,0,0]]
}'


# 8. История
echo "Player1 History:"
curl -s -X GET "http://localhost:5000/matches/history" \
  -H "Authorization: Bearer P1_TOKEN"

echo "Player2 History:"
curl -s -X GET "http://localhost:5000/matches/history" \
  -H "Authorization: Bearer P2_TOKEN"