from main import db
from uuid import UUID 
from datetime import datetime, timezone
from typing import Optional, List
from domain.model.board import ActiveMatch, MatchField
from di.dependency_hub import DependencyHub
from datasource.model.storage_model import MatchRecord, PlayerStats
from datasource.service.storage_svc import StorageService 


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
        
    # Метод обновления
    def update_player_stats(self, user_id: UUID, win: bool = False, draw: bool = False):
        print(f"DEBUG: user_id={user_id}")
        
        if user_id is None:
            return
            
        stats = db.session.query(PlayerStats).filter_by(user_id=user_id).first()
        if not stats:
            stats = PlayerStats(user_id=user_id)
            db.session.add(stats)
        
        # безопасное обновление полей класса PlayerStats
        stats.wins = (stats.wins or 0) + (1 if win else 0)
        stats.losses = (stats.losses or 0) + (1 if not win and not draw else 0)
        stats.draws = (stats.draws or 0) + (1 if draw else 0)
        stats.total_games = (stats.total_games or 0) + 1
        stats.win_rate = stats.wins / stats.total_games if stats.total_games > 0 else 0.0
        
        print("DEBUG: update_player_stats SUCCESS!")

    def get_top_players(self, limit: int):
        return self._hub.storage_service.get_top_players(limit) 
    
    def get_user_history(self, user_uuid: UUID, limit: int = 50) -> List[dict]:
        """История завершенных матчей пользователя"""
        matches = self._hub.storage_service.get_user_completed_matches(user_uuid, limit)
        return [{
            "match_id": str(m.id),
            "status": m.status,
            "winner": str(m.winner_id) if m.winner_id else None,
            "is_ai_game": getattr(m, 'is_ai_game', False),
            "created_at": m.created_at.isoformat(),
            "finished_at": m.finished_at.isoformat() if m.finished_at else None
        } for m in matches]
        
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
            match_record.finished_at = datetime.now(timezone.utc)
            match_record.status = "winner" if winner else "draw"
            match_record.winner_id = match_record.player1_id if winner == 1 else (match_record.player2_id if winner == -1 else None)
         
          # Обновляем статистику победителя/проигравшего
            if match_record.winner_id:
                self.update_player_stats(match_record.winner_id, win=True)
                loser_id = match_record.player2_id if match_record.winner_id == match_record.player1_id else match_record.player1_id
                if loser_id:
                    self.update_player_stats(loser_id, win=False)
            else:
                # Ничья
                if match_record.player1_id:
                    self.update_player_stats(match_record.player1_id, draw=True)
                if match_record.player2_id:
                    self.update_player_stats(match_record.player2_id, draw=True)
        
        else:
            match_record.status = "active"  # Следующий игрок
            # 5. PvP: переключение хода
            if not match_record.is_ai_game:
                next_player = (
                    match_record.player2_id if match_record.current_turn_player_id == match_record.player1_id 
                            else match_record.player1_id)
                match_record.current_turn_player_id = next_player

        #6. AI ход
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
                    match_record.finished_at = datetime.now(timezone.utc)
                    # статистика
                    self.update_player_stats(match_record.player1_id, win=(winner == 1))
                else:
                    match_record.current_turn_player_id = match_record.player1_id


        # 7. Сохраняем ТОЛЬКО активные!
        if not completed:
            self._hub.storage_service.persist_match(current_match, player_id)
            
        db.session.commit()
        
        return current_match
