from functools import wraps
from flask import request, jsonify, g
from typing import Optional
import base64
from uuid import UUID

def user_authenticator(required: bool = True):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            auth = request.authorization
            print(f"AUTH DEBUG: {auth}")  # DEBUG
            
            if not auth:
                if required:
                    return jsonify({"error": "Authorization required"}), 401
                return f(*args, **kwargs)
            
            try:
                # Flask уже декодировал! НЕТ base64.b64decode!
                credentials = auth.username + ':' + auth.password  # ← ПРОСТО СКЛЕИВАЕТ!
                login, password = credentials.split(':', 1)
                print(f"PARSED: login='{login}' password='{password}'")
            except Exception as e:
                print(f"PARSE ERROR: {e}")
                return jsonify({"error": "Invalid authorization header"}), 401
            
            from datasource.service.user_svc import UserService
            user_service = UserService()
            
            user_uuid = user_service.login(login, password)
            print(f"LOGIN RESULT: {user_uuid}")
            
            if user_uuid:
                g.current_user_id = user_uuid
                return f(*args, **kwargs)
            elif required:
                return jsonify({"error": "Invalid credentials"}), 401
            else:
                return f(*args, **kwargs)
        return decorated_function
    return decorator
