from __future__ import annotations
from uuid import UUID
from abc import ABC, abstractmethod
from typing import Optional
from domain.model.board import ActiveMatch

class StorageServiceInterface(ABC):
    @abstractmethod
    def persist_match(self, match: ActiveMatch, player_id: Optional[UUID] = None) -> None:
        ...

    @abstractmethod
    def fetch_match(self, match_id: str) -> Optional[ActiveMatch]:
        ...


