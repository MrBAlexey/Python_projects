from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Tuple, Optional
from domain.model.board import ActiveMatch

class MatchEngineInterface(ABC):
    @abstractmethod
    def calculate_move(self, match: ActiveMatch) -> Tuple[int, int]:
        ...

    @abstractmethod
    def verify_move(self, proposed_field: MatchField, current_match: ActiveMatch) -> bool:
        ...

    @abstractmethod
    def check_completion(self, match: ActiveMatch) -> Tuple[bool, Optional[int]]:
        ...
