from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager

db = SQLAlchemy()  # Глобальный экземпляр
jwt = JWTManager()