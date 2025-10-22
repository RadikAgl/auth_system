from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.conf import settings
from .serializers import RegisterSerializer, LoginSerializer, UserSerializer, UserUpdateSerializer
from .jwt import encode_access, encode_refresh, decode_jwt, gen_jti
from .models import RefreshToken, BlacklistedAccessToken
import datetime

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        s = RegisterSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        user = s.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        s = LoginSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        email = s.validated_data["email"]
        password = s.validated_data["password"]
        user = User.objects.filter(email=email).first()
        if not user or not user.check_password(password):
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        if not user.is_active:
            return Response({"detail": "User inactive"}, status=status.HTTP_403_FORBIDDEN)
        access_jti = gen_jti()
        refresh_jti = gen_jti()
        access = encode_access(user, jti=access_jti)
        refresh = encode_refresh(user, jti=refresh_jti)
        RefreshToken.objects.create(
            user=user,
            jti=refresh_jti,
            expires_at=timezone.now() + datetime.timedelta(seconds=settings.REFRESH_TTL_SECONDS),
            user_agent=request.META.get("HTTP_USER_AGENT", "")[:255],
            ip=request.META.get("REMOTE_ADDR"),
        )
        return Response({"access": access, "refresh": refresh})


class RefreshView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        token = request.data.get("refresh")
        if not token:
            return Response({"detail": "refresh is required"}, status=400)
        try:
            payload = decode_jwt(token)
        except Exception:
            return Response({"detail": "Invalid token"}, status=401)
        if payload.get("type") != "refresh":
            return Response({"detail": "Invalid token type"}, status=401)
        jti = payload.get("jti")
        user_id = payload.get("sub")
        try:
            rt = RefreshToken.objects.select_related("user").get(jti=jti, user_id=user_id)
        except RefreshToken.DoesNotExist:
            return Response({"detail": "Refresh not found"}, status=401)
        if not rt.is_active:
            return Response({"detail": "Refresh revoked/expired"}, status=401)
        access = encode_access(rt.user)
        return Response({"access": access})


class LogoutView(APIView):
    def post(self, request):
        refresh = request.data.get("refresh")
        if refresh:
            try:
                payload = decode_jwt(refresh)
                if payload.get("type") == "refresh":
                    RefreshToken.objects.filter(
                        jti=payload.get("jti"),
                        user=request.user,
                        revoked_at__isnull=True
                    ).update(revoked_at=timezone.now())
            except Exception:
                pass
        else:
            RefreshToken.objects.filter(user=request.user, revoked_at__isnull=True).update(revoked_at=timezone.now())
        auth = request.auth or {}
        access_jti = auth.get("jti") if isinstance(auth, dict) else None
        if access_jti:
            expires_at = datetime.datetime.fromtimestamp(auth.get("exp"), tz=datetime.timezone.utc)
            BlacklistedAccessToken.objects.get_or_create(
                jti=access_jti,
                defaults={"user": request.user, "expires_at": expires_at},
            )
        return Response(status=204)


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        s = UserUpdateSerializer(request.user, data=request.data, partial=True)
        s.is_valid(raise_exception=True)
        s.save()
        return Response(UserSerializer(request.user).data)

    def delete(self, request):
        request.user.is_active = False
        request.user.save(update_fields=["is_active"])
        RefreshToken.objects.filter(user=request.user, revoked_at__isnull=True).update(revoked_at=timezone.now())
        return Response(status=204)
