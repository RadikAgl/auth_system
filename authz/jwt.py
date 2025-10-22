import jwt
import uuid
from django.conf import settings
from django.utils import timezone


def now_ts():
    return int(timezone.now().timestamp())


def gen_jti() -> str:
    return uuid.uuid4().hex


def encode_access(user, jti=None, ttl=None) -> str:
    jti = jti or gen_jti()
    ttl = ttl or settings.ACCESS_TTL_SECONDS
    iat = now_ts()
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "jti": jti,
        "iat": iat,
        "exp": iat + int(ttl),
        "type": "access",
    }
    return jwt.encode(payload, settings.AUTH_JWT_SECRET, algorithm="HS256")


def encode_refresh(user, jti=None, ttl=None) -> str:
    jti = jti or gen_jti()
    ttl = ttl or settings.REFRESH_TTL_SECONDS
    iat = now_ts()
    payload = {
        "sub": str(user.id),
        "jti": jti,
        "iat": iat,
        "exp": iat + int(ttl),
        "type": "refresh",
    }
    return jwt.encode(payload, settings.AUTH_JWT_SECRET, algorithm="HS256")


def decode_jwt(token: str) -> dict:
    return jwt.decode(token, settings.AUTH_JWT_SECRET, algorithms=["HS256"])
