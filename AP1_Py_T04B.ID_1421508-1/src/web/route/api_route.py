from uuid import UUID
from flask import Blueprint, request, jsonify
from web.module.game_mgr import GameManager
from web.mapper.api_mapper import ApiDomainMapper
from di.dependency_hub import DependencyHub
from flask import g

match_blueprint = Blueprint("match", __name__)

from web.auth import user_authenticator

# роуты БЕЗ авторизации:
@match_blueprint.route("/signup", methods=["POST"])
@user_authenticator(required=False)  # Не требуется
def signup():
    from datasource.service.user_svc import UserService
    
    data = request.get_json()
    login, password = data['login'], data['password']
    
    user_service = UserService()
    success = user_service.signup(login, password)
    
    if success:
        return jsonify({"success": True}), 201
    return jsonify({"error": "Login exists"}), 400


@match_blueprint.route("/login", methods=["POST"])
@user_authenticator(required=False)  # Не требуется
def login():
    user_id = getattr(g, 'current_user_id', None)
    
    if user_id:
        return jsonify({
            "success": True, 
            "user_id": str(user_id)
        }), 200
    return jsonify({"error": "Invalid credentials"}), 401


@match_blueprint.route("/user/<uuid:user_id>", methods=["GET"])
@user_authenticator(required=True)
def get_user(user_id: UUID):
    from datasource.service.user_svc import UserService
    user_service = UserService()
    user = user_service.get_user(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({
        "id": str(user.id),
        "login": user.login
    }), 200


@match_blueprint.route("/match", methods=["POST"])
@user_authenticator(required=True)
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

@match_blueprint.route("/match/<match_id>", methods=["GET"])
@user_authenticator(required=True)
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

@match_blueprint.route("/match/<match_id>/turn", methods=["POST"])
@user_authenticator(required=True)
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
        "completed": bool(completed),  # True/False → JSON
        "winner": str(winner) if winner else None
    })

@match_blueprint.route("/matches", methods=["GET"])
@user_authenticator(required=True)
def list_available_matches():
    """Список игр WAITING"""
    from datasource.model.storage_model import MatchRecord
    from main import db
    
    waiting_matches = db.session.query(MatchRecord).filter_by(
        player2_id=None, 
        status="waiting"
    ).limit(10).all()
    
    matches = [{
        "match_id": str(match.id),
        "player1": str(match.player1_id),
        "status": str(match.status)
    } for match in waiting_matches]
    
    return jsonify({"matches": matches})

@match_blueprint.route("/match/<match_id>/join", methods=["POST"])
@user_authenticator(required=True)
def join_match(match_id: str):
        # ВАЛИДАЦИЯ UUID ПЕРЕД запросом
    try:
        uuid_obj = UUID(match_id)
    except ValueError:
        return jsonify({"error": "Invalid match ID format"}), 400
    
    user_id = g.current_user_id 
    
    from datasource.model.storage_model import MatchRecord
    from main import db
    
    match = db.session.query(MatchRecord).filter_by(id=UUID(match_id)).first()
    if not match or match.player2_id:
        return jsonify({"error": "Match not available"}), 400
    
    match.player2_id = user_id 
    match.status = "active"
    db.session.commit()
    
    return jsonify({"success": True, "status": "player_turn"})


# ИГРА с ИИ
@match_blueprint.route("/match/ai", methods=["POST"])
@user_authenticator(required=True)
def start_ai_match():
    from datasource.model.storage_model import MatchRecord
    from main import db
    user_id = g.current_user_id
    manager = GameManager()
    new_match = manager.start_new_match(user_id)
    
    # Отметить как AI игру
    match_record = db.session.query(MatchRecord).filter_by(id=new_match.match_id).first()
    match_record.is_ai_game = True
    match_record.status = "active"  # AI игра сразу активна
    db.session.commit()
    
    api_response = ApiDomainMapper.domain_to_api(new_match)
    return jsonify({
        "match_id": api_response.match_id,
        "field": api_response.field.cells,
        "ai_mode": True
    }), 201