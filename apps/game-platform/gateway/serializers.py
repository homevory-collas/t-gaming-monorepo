"""
Serializers for T-Group Gateway
"""
from rest_framework import serializers
from .client import TGroupUser, TGroupTeam, TGroupProject


class TGroupUserSerializer(serializers.Serializer):
    id = serializers.CharField()
    username = serializers.CharField()
    email = serializers.EmailField()
    full_name = serializers.CharField()
    avatar_url = serializers.URLField(allow_null=True, required=False)
    teams = serializers.ListField(child=serializers.DictField(), required=False)
    permissions = serializers.ListField(child=serializers.CharField(), required=False)
    is_active = serializers.BooleanField(default=True)


class TGroupTeamSerializer(serializers.Serializer):
    id = serializers.CharField()
    name = serializers.CharField()
    slug = serializers.CharField()
    description = serializers.CharField(allow_blank=True)
    members = serializers.ListField(child=serializers.DictField(), required=False)
    projects = serializers.ListField(child=serializers.DictField(), required=False)


class TGroupProjectSerializer(serializers.Serializer):
    id = serializers.CharField()
    name = serializers.CharField()
    slug = serializers.CharField()
    description = serializers.CharField(allow_blank=True)
    team_id = serializers.CharField()
    status = serializers.CharField()
    settings = serializers.DictField(required=False)


class NotificationSendSerializer(serializers.Serializer):
    user_ids = serializers.ListField(
        child=serializers.CharField(),
        min_length=1,
        max_length=1000
    )
    template = serializers.CharField(max_length=100)
    context = serializers.DictField(required=False, default=dict)
    channels = serializers.ListField(
        child=serializers.ChoiceField(choices=["in_app", "email", "push", "sms", "webhook"]),
        required=False,
        default=["in_app", "email"]
    )


class WebhookEventSerializer(serializers.Serializer):
    event_type = serializers.ChoiceField(choices=[
        "user.created",
        "user.updated", 
        "user.deleted",
        "team.member_added",
        "team.member_removed",
        "project.created",
        "project.updated",
        "subscription.changed",
        "billing.usage_updated",
    ])
    payload = serializers.DictField()
    timestamp = serializers.DateTimeField()
    signature = serializers.CharField(required=False)
