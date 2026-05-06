from typing import Optional
from uuid import uuid4, UUID
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db 
from datasource.model.storage_model import User
from web.model.api_model import JwtRequest, JwtResponse, RefreshJwtRequest
from web.jwt_provider import JwtProvider

class UserService:
    def __init__(self):
        self.jwt_provider = JwtProvider()
    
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

    def authorize(self, jwt_request: JwtRequest) -> Optional[JwtResponse]:
        """Авторизация -> JwtResponse с токенами"""
        user = db.session.query(User).filter_by(login=jwt_request.login).first()
        if user and check_password_hash(user.password_hash, jwt_request.password):
            access_token = self.jwt_provider.generate_access_token(user)
            refresh_token = self.jwt_provider.generate_refresh_token(user)
            return JwtResponse(type="bearer", accessToken=access_token, refreshToken=refresh_token)
        return None

    def refresh_access(self, refresh_token: str) -> Optional[JwtResponse]:
        """Обновление accessToken по refreshToken"""
        if not self.jwt_provider.validate_refresh_token(refresh_token):
            return None
        
        user_uuid = self.jwt_provider.get_uuid_from_token(refresh_token)
        user = db.session.query(User).filter_by(id=user_uuid).first()
        if not user:
            return None
        
        access_token = self.jwt_provider.generate_access_token(user)
        return JwtResponse(type="bearer", accessToken=access_token, refreshToken=refresh_token)

    def refresh_token(self, refresh_token: str) -> Optional[JwtResponse]:
        """Полное обновление обоих токенов"""
        if not self.jwt_provider.validate_refresh_token(refresh_token):
            return None
        
        user_uuid = self.jwt_provider.get_uuid_from_token(refresh_token)
        user = db.session.query(User).filter_by(id=user_uuid).first()
        if not user:
            return None
        
        access_token = self.jwt_provider.generate_access_token(user)
        new_refresh_token = self.jwt_provider.generate_refresh_token(user)
        return JwtResponse(type="bearer", accessToken=access_token, refreshToken=new_refresh_token)
