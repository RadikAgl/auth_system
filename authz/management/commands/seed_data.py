from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from authz.models import Role, Resource, Action, Permission, RolePermission, UserRole


class Command(BaseCommand):
    help = "Seed initial roles, resources, actions, permissions, users"

    def handle(self, *args, **options):
        User = get_user_model()

        admin_role, _ = Role.objects.get_or_create(key="admin", defaults={"name": "Administrator", "is_system": True})
        user_role, _ = Role.objects.get_or_create(key="user", defaults={"name": "User", "is_system": True})

        doc_res, _ = Resource.objects.get_or_create(key="document", defaults={"name": "Document"})
        for key, name in [("read", "Read"), ("create", "Create"), ("update", "Update"), ("delete", "Delete")]:
            Action.objects.get_or_create(key=key, defaults={"name": name})

        read = Action.objects.get(key="read")
        create = Action.objects.get(key="create")
        update = Action.objects.get(key="update")
        delete = Action.objects.get(key="delete")

        def perm(resource, action, scope):
            p, _ = Permission.objects.get_or_create(resource=resource, action=action, scope=scope)
            return p

        for act in [read, create, update, delete]:
            RolePermission.objects.get_or_create(role=admin_role, permission=perm(doc_res, act, "any"))

        RolePermission.objects.get_or_create(role=user_role, permission=perm(doc_res, read, "own"))
        RolePermission.objects.get_or_create(role=user_role, permission=perm(doc_res, create, "any"))
        RolePermission.objects.get_or_create(role=user_role, permission=perm(doc_res, update, "own"))
        RolePermission.objects.get_or_create(role=user_role, permission=perm(doc_res, delete, "own"))

        admin_email = "admin@mail.ru"
        user_email = "user@mail.ru"
        if not User.objects.filter(email=admin_email).exists():
            admin = User.objects.create_user(email=admin_email, password="admin12345", first_name="Admin",
                                             is_staff=True, is_superuser=True)
            UserRole.objects.get_or_create(user=admin, role=admin_role)
            self.stdout.write(self.style.SUCCESS(f"Created admin {admin_email} / admin12345"))
        else:
            admin = User.objects.get(email=admin_email)
            UserRole.objects.get_or_create(user=admin, role=admin_role)

        if not User.objects.filter(email=user_email).exists():
            user = User.objects.create_user(email=user_email, password="user12345", first_name="User")
            UserRole.objects.get_or_create(user=user, role=user_role)
            self.stdout.write(self.style.SUCCESS(f"Created user {user_email} / user12345"))
        else:
            user = User.objects.get(email=user_email)
            UserRole.objects.get_or_create(user=user, role=user_role)

        self.stdout.write(self.style.SUCCESS("Seeding completed"))
