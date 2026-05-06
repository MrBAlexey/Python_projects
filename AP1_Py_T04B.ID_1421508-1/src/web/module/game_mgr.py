from uuid import UUID 
from typing import Optional, List
from domain.model.board import ActiveMatch, MatchField
from di.dependency_hub import DependencyHub
from datasource.model.storage_model import MatchRecord
from main import db

class GameManager:
    """Central controller for match operations"""
    
    def __init__(self):
        self._hub = DependencyHub.get_instance()
    
    def start_new_match(self, player_id: UUID) -> ActiveMatch:
        """Create and persist new match"""
        new_match = ActiveMatch.create_new()
        self._hub.storage_service.persist_match(new_match, player_id)  # Передаём игрока
        match_record = self._hub.match_repo.session.query(MatchRecord).filter_by(id=new_match.match_id).first()
        match_record.current_turn_player_id = player_id  # Player1 начинает!
        db.session.commit()
        return new_match
    
    def retrieve_match(self, match_id: str) -> Optional[ActiveMatch]:
        """Fetch existing match by ID"""
        return self._hub.storage_service.fetch_match(match_id)
    
    def process_turn(self, match_id: str, player_field: List[List[int]], player_id: UUID) -> Optional[ActiveMatch]:
        """Многопользовательская логика: чередование игроков"""
        current_match = self.retrieve_match(match_id)
        if not current_match:
            return None
        # Проверка победителя
        compltd, win_player = self._hub.match_engine.check_completion(current_match)
        if compltd and win_player:
            return None 

        # 1. Валидация хода
        proposed_field = MatchField(player_field)
        if not self._hub.match_engine.verify_move(proposed_field, current_match):
            return None
        
        # 2. Проверяем чей ход (по состоянию БД)
        match_record = self._hub.match_repo.session.query(MatchRecord).filter_by(id=UUID(match_id)).first()
        if not match_record:
            return None
        
        # Player1 начинает
        is_player1_turn = match_record.player1_id == player_id
        if (match_record.status != "active" or 
            (match_record.current_turn_player_id is None and match_record.player2_id is None and not is_player1_turn) 
            or
            (match_record.current_turn_player_id is not None and match_record.current_turn_player_id != player_id)):
            return None
        
        # 3. Применяем ход
        current_match.field = proposed_field
        
        # 4. Проверяем завершение
        completed, winner = self._hub.match_engine.check_completion(current_match)
        if completed:
            match_record.status = "winner" if winner else "draw"
            match_record.winner_id = match_record.player1_id if winner == 1 else match_record.player2_id
        else:
            match_record.status = "active"  # Следующий игрок
        
        #5 AI ход
        if match_record.is_ai_game:
            ai_move = self._hub.match_engine.calculate_move(current_match)
            if ai_move:
                row, col = ai_move
                current_match.field.update_cell(row, col, -1)
                completed, winner = self._hub.match_engine.check_completion(current_match)
                if completed:
                    match_record.status = "winner" if winner != 0 else "draw" 
                    if winner == 1:
                        match_record.winner_id = match_record.player1_id
                else:
                    match_record.current_turn_player_id = match_record.player1_id

        # 6. PvP: переключение хода
        if not match_record.is_ai_game and not completed:
            next_player = (
                match_record.player2_id if match_record.current_turn_player_id == match_record.player1_id 
                        else match_record.player1_id)
            match_record.current_turn_player_id = next_player

        # 7. Сохраняем
        self._hub.storage_service.persist_match(current_match, player_id)
        db.session.commit()
        
        return current_match
