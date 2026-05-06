from uuid import UUID
from flask import Blueprint, request, jsonify
from web.module.game_mgr import GameManager
from web.mapper.api_mapper import ApiDomainMapper
from di.dependency_hub import DependencyHub
from flask import g
from web.auth import jwt_auth_required, refresh_access_only
from web.model.api_model import JwtRequest
from datasource.service.user_svc import UserService
from datasource.model.storage_model import MatchRecord, User, PlayerStats
from main import db

match_blueprint = Blueprint("match", __name__)
# РЕГИСТРАЦИЯ
# === AUTH ROUTES (JSON + JWT) ===
@match_blueprint.route("/auth/signup", methods=["POST"])
def signup():
    data = request.get_json()
    user_service = UserService()
    success = user_service.signup(data['login'], data['password'])
    if success:
        return jsonify({"success": True}), 201
    return jsonify({"error": "Login exists"}), 400

# ЛОГИН
@match_blueprint.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    jwt_request = JwtRequest(**data)
    user_service = UserService()
    response = user_service.authorize(jwt_request)
    if response:
        return jsonify({
            "type": response.type,
            "accessToken": response.accessToken,
            "refreshToken": response.refreshToken
        }), 200
    return jsonify({"error": "Invalid credentials"}), 401

# ОБНОВЛЕНИЕ ДОСТУПОВ
@match_blueprint.route("/auth/refresh/access", methods=["POST"])
@refresh_access_only()
def refresh_access():
    data = request.get_json()
    refresh_token = data.get('refreshToken')
    if not refresh_token:
        return jsonify({"error": "Refresh token required"}), 400
    user_service = UserService()
    response = user_service.refresh_access(refresh_token)
    if response:
        return jsonify({
            "type": response.type,
            "accessToken": response.accessToken,
            "refreshToken": response.refreshToken
        }), 200
    return jsonify({"error": "Invalid refresh token"}), 401

# ОБНОВЛЕНИЕ ВСЕХ ТОКЕНОВ
@match_blueprint.route("/auth/refresh/token", methods=["POST"])
@jwt_auth_required(required=False)  # Разрешаем refresh без access
def refresh_full_token():
    data = request.get_json()
    refresh_token = data.get('refreshToken')
    if not refresh_token:
        return jsonify({"error": "Refresh token required"}), 400
    user_service = UserService()
    response = user_service.refresh_token(refresh_token)
    if response:
        return jsonify({
            "type": response.type,
            "accessToken": response.accessToken,
            "refreshToken": response.refreshToken
        }), 200
    return jsonify({"error": "Invalid refresh token"}), 401

# ИНФРМАЦИЯ О ЮЗЕРЕ
@match_blueprint.route("/auth/user", methods=["GET"])
@jwt_auth_required(required=True)
def get_current_user():
    user_service = UserService()
    user = user_service.get_user(g.current_user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({
        "id": str(user.id),
        "login": user.login
    }), 200

# СОЗДАНИЕ ИГРЫ
# === GAME ROUTES (все с JWT) ===
@match_blueprint.route("/match", methods=["POST"])
@jwt_auth_required(required=True)
def initiate_match():
    user_id = g.current_user_id 
    manager = GameManager()
    new_match = manager.start_new_match(user_id)
    api_response = ApiDomainMapper.domain_to_api(new_match)
    return jsonify({
        "match_id": api_response.match_id,
        "field": api_response.field.cells,
        "completed": api_response.completed
    }), 201

# ПОЛУЧИТЬ ИНФОРМАЦИЮ О МАТЧЕ
@match_blueprint.route("/match/<match_id>", methods=["GET"])
@jwt_auth_required(required=True)
def get_match_status(match_id: str):
    manager = GameManager()
    match = manager.retrieve_match(match_id)
    if not match:
        return jsonify({"error": "Match not found"}), 404
    hub = DependencyHub.get_instance()
    api_response = ApiDomainMapper.domain_to_api(match)
    return jsonify({
        "match_id": api_response.match_id,
        "field": api_response.field.cells,
        "completed": hub.match_engine.check_completion(match)[0]
    })

# СДЕЛАТЬ ХОД
@match_blueprint.route("/match/<match_id>/turn", methods=["POST"])
@jwt_auth_required(required=True)
def execute_turn(match_id: str):
    user_id = g.current_user_id 
    manager = GameManager()
    try:
        request_data = request.get_json(force=True)
    except Exception:
        return jsonify({"error": "Invalid JSON"}), 400
    if not request_data or "field" not in request_data:
        return jsonify({"error": "Field data required"}), 400
    player_field = request_data["field"]
    updated_match = manager.process_turn(match_id, player_field, user_id)
    if not updated_match:
        return jsonify({"error": "Invalid move or not your turn"}), 400
    hub = DependencyHub.get_instance()
    api_response = ApiDomainMapper.domain_to_api(updated_match)
    completed, winner = hub.match_engine.check_completion(updated_match)
    return jsonify({
        "match_id": api_response.match_id,
        "field": api_response.field.cells,
        "completed": bool(completed),
        "winner": str(winner) if winner else None
    })

# НАХОДИТ МАТЧ
@match_blueprint.route("/matches", methods=["GET"])
@jwt_auth_required(required=True)
def list_available_matches():
    waiting_matches = db.session.query(MatchRecord).filter_by(
        player2_id=None, status="waiting"
    ).limit(10).all()
    matches = [{
        "match_id": str(match.id),
        "player1": str(match.player1_id),
        "status": str(match.status)
    } for match in waiting_matches]
    return jsonify({"matches": matches})

# ПРИСОЕДИНЕНИЕ К МАТЧУ
@match_blueprint.route("/match/<match_id>/join", methods=["POST"])
@jwt_auth_required(required=True)
def join_match(match_id: str):
    try:
        uuid_obj = UUID(match_id)
    except ValueError:
        return jsonify({"error": "Invalid match ID format"}), 400
        
    match = db.session.query(MatchRecord).filter_by(id=uuid_obj).first()
    if not match or match.player2_id:
        return jsonify({"error": "Match not available"}), 400
    match.player2_id = g.current_user_id 
    match.status = "active"
    db.session.commit()
    return jsonify({"success": True, "status": "player_turn"})

# СОЗДАТЬ МАТЧ С ИИ
@match_blueprint.route("/match/ai", methods=["POST"])
@jwt_auth_required(required=True)
def start_ai_match():
    user_id = g.current_user_id
    manager = GameManager()
    new_match = manager.start_new_match(user_id)
    match_record = db.session.query(MatchRecord).filter_by(id=new_match.match_id).first()
    match_record.is_ai_game = True
    match_record.status = "active"
    db.session.commit()
    api_response = ApiDomainMapper.domain_to_api(new_match)
    return jsonify({
        "match_id": api_response.match_id,
        "field": api_response.field.cells,
        "ai_mode": True
    }), 201

# ИСТОРИЯ ИГР
@match_blueprint.route("/matches/history", methods=["GET"])
@jwt_auth_required(required=True)
def get_user_history():
    user_uuid = UUID(str(g.current_user_id))
    manager = GameManager()
    history = manager.get_user_history(user_uuid)  # ← Через сервис
    
    return jsonify({"history": history})

# ПОЛУЧИТЬ СПИСОК ЛИДЕРОВ
@match_blueprint.route("/matches/leaderboard/<int:limit>", methods=["GET"])
@jwt_auth_required(required=True) 
def get_leaderboard(limit: int):
    manager = GameManager()
    top_players = manager.get_top_players(limit) 
    
    return jsonify({
        "leaderboard": [{
            "uuid": str(row.uuid),
            "login": row.login,
            "wins": row.wins or 0,
            "win_ratio": round(float(row.win_ratio or 0.0), 3)  # Процент побед к поражениям
        } for row in top_players]
    })

