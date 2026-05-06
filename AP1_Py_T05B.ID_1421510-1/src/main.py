from flask import Flask
from dotenv import load_dotenv
from extensions import db, jwt
from datetime import timedelta
from datasource.model.storage_model import PlayerStats
import os

load_dotenv()

def create_app() -> Flask:
    app = Flask(__name__)
    
    # Конфигурация БД
    db_url = os.getenv('DATABASE_URL')
    
    if db_url and 'postgresql' in db_url:
        # PostgreSQL
        app.config['SQLALCHEMY_DATABASE_URI'] = db_url
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {} 
    else:
        # SQLite fallback
        db_path = os.path.join(os.getcwd(), 'instance', 'tictactoe.db')
        app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
        app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
            'connect_args': {'check_same_thread': False}
        }
    
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # JWT конфигурация
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'super-secret-key-change-in-prod')
    app.config['JWT_TOKEN_LOCATION'] = ['headers'] 
    app.config['JWT_ACCESS_TOKEN_REQUIRES_VERIFICATION'] = False 

    db.init_app(app)  # Инициализация БД
    jwt.init_app(app)
    
    with app.app_context():
        from datasource.model.storage_model import User, FieldRecord, MatchRecord, GameState
        from web.route.api_route import match_blueprint
        app.register_blueprint(match_blueprint)
        
        db.create_all()
        print("БАЗА ДАННЫХ СОЗДАНА!")
    
    return app

if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000, debug=True)
