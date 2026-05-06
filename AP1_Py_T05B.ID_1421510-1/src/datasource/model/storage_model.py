from extensions import db
from uuid import UUID, uuid4 
import uuid
from datetime import datetime, timezone

class User(db.Model):
    id = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid4)
    login = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

class FieldRecord(db.Model):
    id = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid4)
    match_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('match_record.id'), nullable=False)
    player_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=True)
    row = db.Column(db.Integer, nullable=False)
    col = db.Column(db.Integer, nullable=False)
    cells = db.Column(db.JSON, nullable=False, default=lambda: [False]*9)  # JSON!

class MatchRecord(db.Model):
    id = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid4)
    player1_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)
    player2_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=True)
    status = db.Column(db.String(20), default='waiting')
    current_turn_player_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=True)
    winner_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=True)       
    is_ai_game = db.Column(db.Boolean, default=False) 
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    finished_at = db.Column(db.DateTime, nullable=True)

class GameState(db.Model):
    id = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid4)
    match_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('match_record.id'), nullable=False)
    turn = db.Column(db.Integer, default=1)
    winner = db.Column(db.UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=True)

class PlayerStats(db.Model):
    __tablename__ = 'player_stats'

    id = db.Column(db.UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = db.Column(db.UUID(as_uuid=True), db.ForeignKey('user.id'), primary_key=True) 
    wins = db.Column(db.Integer, default=0)
    losses = db.Column(db.Integer, default=0)
    draws = db.Column(db.Integer, default=0)
    total_games = db.Column(db.Integer, default=0)
    win_rate = db.Column(db.Float, default=0.0)

    user = db.relationship('User', backref='stats')