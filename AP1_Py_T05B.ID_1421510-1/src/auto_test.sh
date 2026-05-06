#!/bin/bash

P1_NAME="Player1"
P2_NAME="Player2"

# ВСТАВЬ ТОКЕНЫ ЗДЕСЬ!
P1_TOKEN=""
P2_TOKEN=""

MATCH_ID=""  # Будет заполнено

# Регистрация игроков
curl -X POST http://localhost:5000/auth/signup \
-H "Content-Type: application/json" \
-d "{\"login\":\"$P1_NAME\",\"password\":\"123\"}"

curl -X POST http://localhost:5000/auth/signup \
-H "Content-Type: application/json" \
-d "{\"login\":\"$P2_NAME\",\"password\":\"123\"}"

# Логин игроков
echo "$P1_NAME Логин"
P1_TOKEN=$(curl -X POST http://localhost:5000/auth/login \
-H "Content-Type: application/json" \
-d "{\"login\":\"$P1_NAME\",\"password\":\"123\"}" \
  | awk -F'"' '/accessToken/ {print $4}')

echo "$P2_NAME Логин"
P2_TOKEN=$(curl -X POST http://localhost:5000/auth/login \
-H "Content-Type: application/json" \
-d "{\"login\":\"$P2_NAME\",\"password\":\"123\"}" \
  | awk -F'"' '/accessToken/ {print $4}')


echo "=== TIC-TAC-TOE PvP ТЕСТ ==="
echo "$P1_NAME: $P1_TOKEN"
echo "$P2_NAME: $P2_TOKEN"

#1. $P1_NAME создаёт игру
echo "$P1_NAME создаёт новую игру..."
MATCH_ID=$(curl -s -X POST http://localhost:5000/match \
  -H "Authorization: Bearer $P1_TOKEN" \
  | awk -F'"' '/match_id/ {print $4}')

echo "Match ID: '$MATCH_ID'"

# 2. $P2_NAME присоединяется
echo "$P2_NAME присоединяется..."
curl -s -X POST "http://localhost:5000/match/$MATCH_ID/join" \
  -H "Authorization: Bearer $P2_TOKEN" \
  -H "Content-Type: application/json"

# 3. Играем до победы $P1_NAME!
echo "Играем: $P1_NAME → $P2_NAME → $P1_NAME (ПОБЕДА!)"
curl -s -X POST "http://localhost:5000/match/$MATCH_ID/turn" \
  -H "Authorization: Bearer $P1_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "field": [[1,0,0],[0,0,0],[0,0,0]]
  }'

curl -s -X POST "http://localhost:5000/match/$MATCH_ID/turn" \
  -H "Authorization: Bearer $P2_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "field": [[1,0,0],[-1,0,0],[0,0,0]]
  }'

curl -s -X POST "http://localhost:5000/match/$MATCH_ID/turn" \
  -H "Authorization: Bearer $P1_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "field": [[1,1,0],[-1,0,0],[0,0,0]]
  }'

curl -s -X POST "http://localhost:5000/match/$MATCH_ID/turn" \
  -H "Authorization: Bearer $P2_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "field": [[1,1,0],[-1,-1,0],[0,0,0]]
  }'

curl -s -X POST "http://localhost:5000/match/$MATCH_ID/turn" \
  -H "Authorization: Bearer $P1_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "field": [[1,1,1],[-1,-1,0],[0,0,0]]
  }'

# 4. Проверяем победу
echo "$P1_NAME History:"
curl -s -X GET "http://localhost:5000/matches/history" \
  -H "Authorization: Bearer $P1_TOKEN"

echo "$P2_NAME History:"
curl -s -X GET "http://localhost:5000/matches/history" \
  -H "Authorization: Bearer $P2_TOKEN"

curl -X GET "http://localhost:5000/matches/leaderboard/5" \
  -H "Authorization: Bearer $P1_TOKEN"

echo "ТЕСТ ЗАВЕРШЁН!"