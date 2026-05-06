from flask import Blueprint, request, jsonify
from web.module.game_mgr import GameManager
from web.mapper.api_mapper import ApiDomainMapper
from di.dependency_hub import DependencyHub

match_blueprint = Blueprint("match", __name__)

@match_blueprint.route("/match", methods=["POST"])
def initiate_match():
    manager = GameManager()
    new_match = manager.start_new_match()
    api_response = ApiDomainMapper.domain_to_api(new_match)
    
    return jsonify({
        "match_id": api_response.match_id,
        "field": api_response.field.cells,
        "completed": False
    }), 201

@match_blueprint.route("/match/<match_id>", methods=["GET"])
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

@match_blueprint.route("/match/<match_id>", methods=["POST"])
def execute_turn(match_id: str):
    manager = GameManager()
    
    try:
        request_data = request.get_json(force=True)
    except Exception:
        return jsonify({"error": "Invalid JSON"}), 400
    
    if not request_data or "field" not in request_data:
        return jsonify({"error": "Field data required"}), 400
    
    player_field = request_data["field"]
    updated_match = manager.process_turn(match_id, player_field)
    
    if not updated_match:
        return jsonify({"error": "Invalid move"}), 400
    
    hub = DependencyHub.get_instance()
    api_response = ApiDomainMapper.domain_to_api(updated_match)
    
    return jsonify({
        "match_id": api_response.match_id,
        "field": api_response.field.cells,
        "completed": hub.match_engine.check_completion(updated_match)[0]
    })
