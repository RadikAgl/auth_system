from rest_framework.permissions import BasePermission
from .models import Permission

HTTP_ACTION_MAP = {
    "GET": "read",
    "POST": "create",
    "PUT": "update",
    "PATCH": "update",
    "DELETE": "delete",
}

class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return bool(user and user.is_authenticated and user.roles.filter(role__key="admin").exists())

class HasAccess(BasePermission):
    def init(self, resource_key: str):
        self.resource_key = resource_key
        self.required_scope = None

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        action_key = HTTP_ACTION_MAP.get(request.method)
        if not action_key:
            return False
        perms = Permission.objects.filter(
            rolepermissionroleuserrole__user=request.user,
            resource__key=self.resource_key,
            action__key=action_key,
        ).values_list("scope", flat=True).distinct()
        scopes = set(perms)
        if "any" in scopes:
            self.required_scope = "any"
            return True
        if "own" in scopes:
            self.required_scope = "own"
            return True
        return False

    def has_object_permission(self, request, view, obj):
        if self.required_scope == "any":
            return True
        if self.required_scope == "own":
            owner_id = getattr(obj, "owner_id", None)
            return owner_id == getattr(request.user, "id", None)
        return False

def HasAccessFor(resource_key: str):
    class _HasAccess(HasAccess):
        def init(self):
            super().init(resource_key)
    return _HasAccess