import jwt
from uuid import UUID
from functools import wraps
from flask import request, jsonify, g, current_app
from web.jwt_provider import JwtProvider
from datetime import datetime

def jwt_auth_required(required: bool = True):
    """Bearer JWT валидация"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            auth_header = request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                if required:
                    return jsonify({"error": "Bearer token required"}), 401
                return f(*args, **kwargs)
            
            try:
                token = auth_header.split(' ')[1]
                jwt_provider = JwtProvider()
                if not jwt_provider.validate_access_token(token):
                    if required:
                        return jsonify({"error": "Invalid or expired token"}), 401
                    return f(*args, **kwargs)

                g.current_user_id = jwt_provider.get_uuid_from_token(token)
                return f(*args, **kwargs)
                
            except jwt.ExpiredSignatureError:
                if required:
                    return jsonify({"error": "Token expired"}), 401
                return f(*args, **kwargs)
            except jwt.InvalidTokenError:
                if required:
                    return jsonify({"error": "Invalid token"}), 401
                return f(*args, **kwargs)
            except Exception:
                if required:
                    return jsonify({"error": "Invalid token"}), 401
                return f(*args, **kwargs)
        return decorated_function
    return decorator

def refresh_access_only():
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            return f(*args, **kwargs)
        return decorated_function
    return decorator
