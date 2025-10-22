from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed
from django.contrib.auth import get_user_model
from django.utils import timezone
from .jwt import decode_jwt
from .models import BlacklistedAccessToken

User = get_user_model()


class JWTAuthentication(BaseAuthentication):
    keyword = b"Bearer"

    def authenticate(self, request):
        auth = get_authorization_header(request).split()
        if not auth or auth[0].lower() != self.keyword.lower():
            return None
        if len(auth) != 2:
            raise AuthenticationFailed("Invalid Authorization header format")
        token = auth[1].decode("utf-8")
        try:
            payload = decode_jwt(token)
        except Exception:
            raise AuthenticationFailed("Invalid token")
        if payload.get("type") != "access":
            raise AuthenticationFailed("Invalid token type")
        jti = payload.get("jti")
        if BlacklistedAccessToken.objects.filter(jti=jti, expires_at__gt=timezone.now()).exists():
            raise AuthenticationFailed("Token revoked")
        try:
            user = User.objects.get(id=payload.get("sub"))
        except User.DoesNotExist:
            raise AuthenticationFailed("User not found")
        if not user.is_active:
            raise AuthenticationFailed("User is inactive")
        return user, payload
