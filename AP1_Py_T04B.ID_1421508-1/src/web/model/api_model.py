from dataclasses import dataclass

@dataclass
class ApiField:
    cells: list[list[int]]

@dataclass
class ApiMatch:
    match_id: str
    field: ApiField
    completed: bool = False 
