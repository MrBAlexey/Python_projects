from dataclasses import dataclass
from uuid import UUID, uuid4
from typing import List, Tuple
from copy import deepcopy

@dataclass
class MatchField:
    grid: List[List[int]]

    def field_size(self) -> int:
        return len(self.grid)

    def cell_value(self, row: int, col: int) -> int:
        return self.grid[row][col]

    def update_cell(self, row: int, col: int, value: int) -> None:
        self.grid[row][col] = value

    def available_moves(self) -> List[Tuple[int, int]]:
        size = self.field_size()
        return [
            (row, col)
            for row in range(size)
            for col in range(len(self.grid[row]))
            if self.grid[row][col] == 0
        ]

    def duplicate(self) -> "MatchField":
        return MatchField(deepcopy(self.grid))

    def to_matrix(self) -> List[List[int]]:
        return deepcopy(self.grid)

@dataclass
class ActiveMatch:
    match_id: UUID
    field: MatchField

    @classmethod
    def create_new(cls, grid_size: int = 3) -> "ActiveMatch":
        empty_grid = [[0 for _ in range(grid_size)] for _ in range(grid_size)]
        return cls(match_id=uuid4(), field=MatchField(empty_grid))
