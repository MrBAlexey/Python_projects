from typing import Optional
from domain.model.board import ActiveMatch
from datasource.storage.game_store import MatchStorage

class MatchRepository:
    """Repository pattern for match persistence"""
    
    def __init__(self, storage: Optional[MatchStorage] = None):
        self._storage = storage or MatchStorage()

    def persist_match(self, match: ActiveMatch) -> None:
        self._storage.store_match(match)

    def fetch_match(self, match_id: str) -> Optional[ActiveMatch]:
        return self._storage.retrieve_match(match_id)
