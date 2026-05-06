from typing import Optional
from uuid import uuid4, UUID
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db 
from datasource.model.storage_model import User

class UserService:
    def signup(self, login: str, password: str) -> bool:
        if db.session.query(User).filter_by(login=login).first():
            return False
        
        user = User(
            id=uuid4(),
            login=login,
            password_hash=generate_password_hash(password)
        )
        db.session.add(user)
        db.session.commit()
        return True
    
    def login(self, login: str, password: str) -> Optional[UUID]:
        user = db.session.query(User).filter_by(login=login).first()
        if user and check_password_hash(user.password_hash, password):
            return user.id
        return None

    def get_user(self, user_id: UUID) -> Optional['User']:
        return db.session.query(User).filter_by(id=user_id).first()
