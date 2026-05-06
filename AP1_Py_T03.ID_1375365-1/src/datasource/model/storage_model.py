from dataclasses import dataclass
from typing import List
from uuid import UUID

@dataclass
class FieldRecord:
    cells: List[List[int]]

@dataclass
class MatchRecord:
    identifier: UUID
    field_data: FieldRecord
