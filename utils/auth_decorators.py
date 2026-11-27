"""Request guards for the classroom authentication flow."""

from functools import wraps

from flask import request

from utils.auth_config import DEMO_AUTH_TOKEN


def require_demo_token(*, missing_token_message):
    """Reject unauthorized requests before calling the protected method."""
    def decorate(method):
        @wraps(method)
        def wrapped(*args, **kwargs):
            token = request.headers.get('Authorization')
            if not token:
                # Keep each endpoint's existing response text.
                return {'message': missing_token_message}, 401
            if token != DEMO_AUTH_TOKEN:
                return {'message': 'Unauthorized invalid token'}, 401
            return method(*args, **kwargs)

        return wrapped

    return decorate
