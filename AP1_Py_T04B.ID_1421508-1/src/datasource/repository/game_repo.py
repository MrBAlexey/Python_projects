from main import db
from uuid import UUID
from typing import Optional
from datasource.model.storage_model import MatchRecord, FieldRecord
from domain.model.board import ActiveMatch
from datasource.mapper.storage_mapper import StorageDomainBridge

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
            if player_id:
                match_rec.player1_id = player_id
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

