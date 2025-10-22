from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from .models import Role, Resource, Action, Permission, UserRole
from .serializers import RoleSerializer, ResourceSerializer, ActionSerializer, PermissionSerializer
from .permissions import IsAdminRole

User = get_user_model()


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]

    @action(detail=True, methods=["post"], url_path="assign/(?P<user_id>[^/.]+)")
    def assign(self, request, pk=None, user_id=None):
        role = self.get_object()
        user = User.objects.get(id=user_id)
        UserRole.objects.get_or_create(user=user, role=role)
        return Response({"detail": "assigned"})

    @action(detail=True, methods=["delete"], url_path="unassign/(?P<user_id>[^/.]+)")
    def unassign(self, request, pk=None, user_id=None):
        role = self.get_object()
        UserRole.objects.filter(user_id=user_id, role=role).delete()
        return Response(status=204)


class ResourceViewSet(viewsets.ModelViewSet):
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]


class ActionViewSet(viewsets.ModelViewSet):
    queryset = Action.objects.all()
    serializer_class = ActionSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]


class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.select_related("resource", "action")
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated, IsAdminRole]
