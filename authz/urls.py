from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views_auth import RegisterView, LoginView, RefreshView, LogoutView, MeView
from .views_admin import RoleViewSet, ResourceViewSet, ActionViewSet, PermissionViewSet
from .views_mock import DocumentViewSet

router = DefaultRouter()
router.register(r"admin/roles", RoleViewSet, basename="role")
router.register(r"admin/resources", ResourceViewSet, basename="resource")
router.register(r"admin/actions", ActionViewSet, basename="action")
router.register(r"admin/permissions", PermissionViewSet, basename="permission")
router.register(r"documents", DocumentViewSet, basename="document")

urlpatterns = [
    path("auth/register", RegisterView.as_view()),
    path("auth/login", LoginView.as_view()),
    path("auth/refresh", RefreshView.as_view()),
    path("auth/logout", LogoutView.as_view()),
    path("auth/me", MeView.as_view()),
    path("", include(router.urls)),
]