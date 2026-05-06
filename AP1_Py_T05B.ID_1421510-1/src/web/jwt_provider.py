from uuid import UUID
from datetime import timedelta
from flask_jwt_extended import (
    create_access_token, 
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    decode_token
)
from flask import current_app
from datasource.model.storage_model import User

class JwtProvider:
    def __init__(self):
        self.access_expires = timedelta(hours=2)
        self.refresh_expires = timedelta(days=30)

    def generate_access_token(self, user: User) -> str:
        """Генерация access токена с UUID пользователя"""
        return create_access_token(
            identity=str(user.id),
            expires_delta=self.access_expires
        )

    def generate_refresh_token(self, user: User) -> str:
        """Генерация refresh токена с UUID пользователя"""
        return create_refresh_token(
            identity=str(user.id),
            expires_delta=self.refresh_expires
        )

    def validate_access_token(self, token: str) -> bool:
        """Валидация access токена"""
        try:
            with current_app.app_context():
                decode_token(token)
            return True
        except:
            return False

    def validate_refresh_token(self, token: str) -> bool:
        """Валидация refresh токена"""
        try:
            with current_app.app_context():
                decode_token(token)
            return True
        except:
            return False

    def get_uuid_from_token(self, token: str) -> UUID:
        """Получение UUID из токена"""
        with current_app.app_context():
            decoded = decode_token(token)
        return UUID(decoded['sub'])
