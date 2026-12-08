from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import current_app, g, jsonify, request

from identity.messages import NOT_AUTHENTICATED


JWT_ALGORITHM = "HS256"


def _jwt_secret():
    return current_app.config.get("JWT_SECRET_KEY") or current_app.config["SECRET_KEY"]


def create_access_token(user_id, role):
    now = datetime.now(timezone.utc)
    expires = now + timedelta(minutes=current_app.config["JWT_ACCESS_TOKEN_MINUTES"])
    return jwt.encode(
        {"sub": str(user_id), "rol": role, "iat": now, "exp": expires},
        _jwt_secret(),
        algorithm=JWT_ALGORITHM,
    )


def auth_required(view=None, *, optional=False):
    def decorate(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            authorization = request.headers.get("Authorization", "")
            if not authorization:
                if optional:
                    g.usuario_id = None
                    g.usuario_role = None
                    return view(*args, **kwargs)
                return jsonify({"error": NOT_AUTHENTICATED}), 401

            scheme, separator, token = authorization.partition(" ")
            if scheme.lower() != "bearer" or not separator or not token:
                return jsonify({"error": NOT_AUTHENTICATED}), 401
            try:
                claims = jwt.decode(
                    token,
                    _jwt_secret(),
                    algorithms=[JWT_ALGORITHM],
                    options={"require": ["exp", "sub", "rol"]},
                )
                user_id = int(claims["sub"])
                role = claims["rol"]
                if not isinstance(role, str) or not role:
                    raise ValueError("Invalid role claim")
            except (jwt.PyJWTError, TypeError, ValueError):
                return jsonify({"error": NOT_AUTHENTICATED}), 401

            g.usuario_id = user_id
            g.usuario_role = role
            return view(*args, **kwargs)

        return wrapped
    return decorate(view) if view is not None else decorate
