from typing import List, Optional
from uuid import UUID
from sqlalchemy import func, desc, case
from extensions import db
from datasource.model.storage_model import User, MatchRecord, PlayerStats
from web.model.api_model import LeaderboardEntry  # Создадим ниже

class LeaderboardService:
    def get_top_players(self, n: int = 10) -> List[LeaderboardEntry]:
        """Топ N игроков по win_rate (победы / все игры)"""
        subquery = db.session.query(
            User.id,
            User.login,
            func.coalesce(func.count(MatchRecord.winner_id), 0).label('wins'),
            func.coalesce(
                func.count(case((MatchRecord.winner_id != User.id, 1))),
                0
            ).label('losses'),
            func.coalesce(
                func.count(case((MatchRecord.winner_id.is_(None), 1))),
                0
            ).label('draws'),
            func.coalesce(
                func.count(MatchRecord.id),
                0
            ).label('total_games')
        ).outerjoin(
            MatchRecord, 
            (MatchRecord.player1_id == User.id) | (MatchRecord.player2_id == User.id)
        ).filter(
            MatchRecord.status.in_(['winner', 'draw']),
            MatchRecord.finished_at.isnot(None)
        ).group_by(User.id, User.login).subquery()

        top_players = db.session.query(
            subquery.c.login,
            subquery.c.wins,
            subquery.c.losses,
            subquery.c.draws,
            subquery.c.total_games,
            (subquery.c.wins / func.nullif(subquery.c.total_games, 0)).label('win_rate')
        ).order_by(desc('win_rate'), desc('wins')).limit(n).all()

        return [
            LeaderboardEntry(
                id=str(row.login),  # Используем login как id
                login=row.login,
                wins=row.wins,
                losses=row.losses,
                draws=row.draws,
                total_games=row.total_games,
                win_rate=float(row.win_rate) if row.total_games > 0 else 0.0
            )
            for row in top_players
        ]
