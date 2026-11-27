"""Shared authorization guard for the classroom API."""

from functools import wraps

from flask import request

from utils.auth_config import DEMO_AUTH_TOKEN


def require_demo_token(method):
    """Reject unauthorized requests before the handler can read or write data."""
    @wraps(method)
    def wrapped(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return {'message': 'Unauthorized access token not found'}, 401
        if token != DEMO_AUTH_TOKEN:
            return {'message': 'Unauthorized invalid token'}, 401
        return method(*args, **kwargs)

    return wrapped
