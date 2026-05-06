from threading import RLock
from typing import Dict, Optional
from uuid import UUID
from domain.model.board import ActiveMatch

class MatchStorage:
    def __init__(self) -> None:
        self._access_lock = RLock()
        self._matches: Dict[str, ActiveMatch] = {}

    def retrieve_match(self, match_id: str) -> Optional[ActiveMatch]:
        with self._access_lock:
            return self._matches.get(match_id)

    def store_match(self, match: ActiveMatch) -> None:
        with self._access_lock:
            self._matches[str(match.match_id)] = match
