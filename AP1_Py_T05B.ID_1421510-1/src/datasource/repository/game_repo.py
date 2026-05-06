from main import db
from uuid import UUID
from typing import Optional
from datasource.model.storage_model import MatchRecord, FieldRecord, User, PlayerStats
from domain.model.board import ActiveMatch
from datasource.mapper.storage_mapper import StorageDomainBridge
from sqlalchemy import desc 

class MatchRepository:
    """Repository pattern for match persistence"""
    
    def __init__(self):
        self.session = db.session
    
    def persist_match(self, match: ActiveMatch, player_id: Optional[UUID] = None) -> None:
        # 1. Ищем СУЩЕСТВУЮЩИЙ матч
        try:
            match_rec = self.session.query(MatchRecord).filter_by(id=match.match_id).first()
        except ValueError:
            return None  # Неправильный UUID → игра не найдена

        if match_rec:
            # ОБНОВЛЯЕМ существующий матч
            match_rec.player2_id = getattr(match, 'player2_id', match_rec.player2_id)
            match_rec.status = getattr(match, 'status', 'active')
            
            # Обновляем поле
            field_data = match.field.to_matrix()
            field_rec = self.session.query(FieldRecord).filter_by(match_id=match.match_id).first()
            if field_rec:
                field_rec.cells = field_data  # UPDATE cells
            else:
                # Создаем поле только если нет
                field_rec = FieldRecord(
                    match_id=match.match_id,
                    row=0, col=0,
                    cells=field_data
                )
                self.session.add(field_rec)
        else:
            # Создаем НОВЫЙ только для /match
            match_rec = MatchRecord(
                id=match.match_id,
                player1_id=player_id,
                player2_id=None,
                status='waiting'
            )
            self.session.add(match_rec)
            self.session.flush()
            
            field_data = match.field.to_matrix()
            field_rec = FieldRecord(
                match_id=match.match_id,
                row=0, col=0,
                cells=field_data
            )
            self.session.add(field_rec)
        
        self.session.commit()  # Один commit в конце

    
    def fetch_match(self, match_id: str) -> Optional[ActiveMatch]:
        try:
            uuid_obj = UUID(match_id)
            match_rec = self.session.query(MatchRecord).filter_by(id=uuid_obj).first()
            if not match_rec:
                return None
                
            field_rec = self.session.query(FieldRecord).filter_by(match_id=uuid_obj).first()
            return StorageDomainBridge.from_storage_format(match_rec, field_rec)
        except ValueError:
            return None  # Любой неправильный UUID → игра не найдена

    """ТОП-N игроков"""
    def get_top_players(self, limit: int):
        return self.session.query(
            User.id.label('uuid'),
            User.login,
            PlayerStats.wins,
            (PlayerStats.losses + PlayerStats.draws).label('total_games'),
            (PlayerStats.wins * 100.0 / 
             (PlayerStats.wins + PlayerStats.losses + PlayerStats.draws + 1)).label('win_ratio')
        ).outerjoin(PlayerStats, PlayerStats.user_id == User.id)\
         .order_by(db.desc('win_ratio'))\
         .limit(limit).all()

    """Завершённые матчи пользователя"""
    def get_user_completed_matches(self, user_uuid: UUID, limit: int = 50):
        from datasource.model.storage_model import MatchRecord  # Локальный импорт
        
        return db.session.query(MatchRecord).filter(
            db.or_(
                MatchRecord.player1_id == user_uuid, 
                MatchRecord.player2_id == user_uuid,
                MatchRecord.winner_id == user_uuid
            ),
            MatchRecord.status.in_(['winner', 'draw']),
            MatchRecord.finished_at.isnot(None)
        ).order_by(MatchRecord.finished_at.desc())\
         .limit(limit).all()