from typing import Optional, List
from domain.model.board import ActiveMatch, MatchField
from di.dependency_hub import DependencyHub

class GameManager:
    """Central controller for match operations"""
    
    def __init__(self):
        self._hub = DependencyHub.get_instance()
    
    def start_new_match(self) -> ActiveMatch:
        """Create and persist new match"""
        new_match = ActiveMatch.create_new()
        self._hub.storage_service.persist_match(new_match)
        return new_match
    
    def retrieve_match(self, match_id: str) -> Optional[ActiveMatch]:
        """Fetch existing match by ID"""
        return self._hub.storage_service.fetch_match(match_id)
    
    def process_turn(self, match_id: str, player_field: List[List[int]]) -> Optional[ActiveMatch]:
        """Process player turn + AI response"""
        current_match = self.retrieve_match(match_id)
        if not current_match:
            return None
        
        proposed_field = MatchField(player_field)
        if not self._hub.match_engine.verify_move(proposed_field, current_match):
            return None
        
        # Apply player move
        current_match.field = proposed_field
        
        # AI responds
        ai_move = self._hub.match_engine.calculate_move(current_match)
        if ai_move:
            row, col = ai_move
            current_match.field.update_cell(row, col, -1)
        
        self._hub.storage_service.persist_match(current_match)
        return current_match
