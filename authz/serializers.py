from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Role, Resource, Action, Permission, RolePermission, UserRole

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name", "is_active", "created_at"]


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["first_name", "last_name"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["email", "first_name", "last_name", "password", "password2"]

    def validate(self, attrs):
        if attrs["password"] != attrs["password2"]:
            raise serializers.ValidationError("Passwords do not match")
        return attrs

    def create(self, validated_data):
        validated_data.pop("password2")
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "key", "name", "description", "is_system"]


class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ["id", "key", "name", "description"]


class ActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Action
        fields = ["id", "key", "name"]


class PermissionSerializer(serializers.ModelSerializer):
    resource = serializers.SlugRelatedField(slug_field="key", queryset=Resource.objects.all())
    action = serializers.SlugRelatedField(slug_field="key", queryset=Action.objects.all())

    class Meta:
        model = Permission
        fields = ["id", "resource", "action", "scope"]


class RolePermissionSerializer(serializers.ModelSerializer):
    role = serializers.SlugRelatedField(slug_field="key", queryset=Role.objects.all())
    permission = PermissionSerializer()

    class Meta:
        model = RolePermission
        fields = ["id", "role", "permission"]


class UserRoleSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())
    role = serializers.SlugRelatedField(slug_field="key", queryset=Role.objects.all())

    class Meta:
        model = UserRole
        fields = ["id", "user", "role"]
