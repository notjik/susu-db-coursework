from functools import wraps
from flask import abort
from flask_login import current_user

def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(403)
            if current_user.role not in roles:
                abort(403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator

from functools import wraps
from flask import abort
from flask_login import current_user
from sqlalchemy import text
from app import db

def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                abort(403)
            if current_user.role not in roles:
                abort(403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator

def call_db_function(sql, **params):
    """Вызов SQL-функции БД, возвращает список dict."""
    result = db.session.execute(text(sql), params)
    columns = result.keys()
    return [dict(zip(columns, row)) for row in result.fetchall()]