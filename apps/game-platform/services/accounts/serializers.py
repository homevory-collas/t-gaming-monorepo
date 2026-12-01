"""
Serializers for Accounts service
"""
from rest_framework import serializers
from .models import User, UserSession, ApiToken


class UserSerializer(serializers.ModelSerializer):
    tgroup_teams = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            "id", "username", "email", "full_name", "avatar_url", "bio",
            "timezone", "locale", "is_game_admin", "is_developer",
            "preferred_platforms", "is_online", "last_activity",
            "tgroup_id", "tgroup_team_id", "tgroup_teams",
            "notification_preferences", "privacy_settings",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "tgroup_id", "tgroup_team_id", "tgroup_teams",
            "is_game_admin", "is_online", "last_activity",
            "created_at", "updated_at",
        ]
    
    def get_tgroup_teams(self, obj):
        return obj.tgroup_teams


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = ["username", "email", "password", "full_name"]
    
    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "full_name", "bio", "avatar_url", "timezone", "locale",
            "preferred_platforms", "notification_preferences", "privacy_settings",
        ]


class UserSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserSession
        fields = [
            "id", "platform", "device_info", "ip_address",
            "is_active", "created_at", "last_activity", "expires_at",
        ]
        read_only_fields = fields


class ApiTokenSerializer(serializers.ModelSerializer):
    token = serializers.CharField(read_only=True)
    
    class Meta:
        model = ApiToken
        fields = [
            "id", "name", "token", "scopes", "rate_limit",
            "is_active", "last_used", "expires_at", "created_at",
        ]
        read_only_fields = ["id", "token", "last_used", "created_at"]


class ApiTokenCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ApiToken
        fields = ["name", "scopes", "rate_limit", "expires_at"]


class TGroupSyncSerializer(serializers.Serializer):
    tgroup_id = serializers.CharField()
    username = serializers.CharField()
    email = serializers.EmailField()
    full_name = serializers.CharField()
    avatar_url = serializers.URLField(allow_blank=True, required=False)
    teams = serializers.ListField(child=serializers.DictField(), required=False)
    permissions = serializers.ListField(child=serializers.CharField(), required=False)
