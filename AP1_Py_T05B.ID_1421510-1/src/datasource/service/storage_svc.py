from uuid import UUID
from typing import List, Optional, Dict
from datasource.repository.game_repo import MatchRepository
from datasource.service.storage_svc_int import StorageServiceInterface
from domain.model.board import ActiveMatch

class StorageService(StorageServiceInterface):
    def __init__(self, repository: MatchRepository):
        self._repository = repository

    def persist_match(self, match: ActiveMatch, player_id: Optional[UUID] = None) -> None:
        self._repository.persist_match(match, player_id)

    def fetch_match(self, match_id: str) -> Optional[ActiveMatch]:
        return self._repository.fetch_match(match_id)

    def get_top_players(self, limit: int):
        return self._repository.get_top_players(limit)

    #    Получить все завершенные игры пользователя
    def get_user_completed_matches(self, user_uuid: UUID, limit: int) -> List[dict]:
        return self._repository.get_user_completed_matches(user_uuid, limit)