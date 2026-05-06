from dataclasses import dataclass
from typing import List
from uuid import UUID

@dataclass
class ApiField:
    cells: list[list[int]]

@dataclass
class ApiMatch:
    match_id: str
    field: ApiField
    completed: bool = False 

@dataclass
class JwtRequest:
    login: str
    password: str

@dataclass
class JwtResponse:
    type: str
    accessToken: str
    refreshToken: str

@dataclass
class RefreshJwtRequest:
    refreshToken: str

@dataclass
class LeaderboardEntry:
    id: str  # login
    login: str
    wins: int
    losses: int
    draws: int
    total_games: int
    win_rate: float
