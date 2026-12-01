"""
Accounts models - Custom User model with T-Group integration
"""
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
import uuid


class User(AbstractUser):
    """
    Custom User model integrated with T-Group
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # T-Group integration
    tgroup_id = models.CharField(max_length=100, unique=True, db_index=True, null=True, blank=True)
    tgroup_team_id = models.CharField(max_length=100, db_index=True, null=True, blank=True)
    tgroup_data = models.JSONField(default=dict, blank=True)
    tgroup_permissions = models.JSONField(default=list, blank=True)
    tgroup_last_sync = models.DateTimeField(null=True, blank=True)
    
    # Profile
    full_name = models.CharField(_("full name"), max_length=255, blank=True)
    avatar_url = models.URLField(max_length=500, blank=True)
    bio = models.TextField(blank=True)
    timezone = models.CharField(max_length=50, default="UTC")
    locale = models.CharField(max_length=10, default="en")
    
    # Game Platform specific
    is_game_admin = models.BooleanField(default=False)
    is_developer = models.BooleanField(default=False)
    preferred_platforms = models.JSONField(default=list, blank=True)
    
    # Status
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    last_activity = models.DateTimeField(null=True, blank=True)
    is_online = models.BooleanField(default=False)
    
    # Settings
    notification_preferences = models.JSONField(default=dict, blank=True)
    privacy_settings = models.JSONField(default=dict, blank=True)
    
    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = ["email"]
    
    class Meta:
        db_table = "accounts_user"
        indexes = [
            models.Index(fields=["tgroup_id"]),
            models.Index(fields=["tgroup_team_id"]),
            models.Index(fields=["is_game_admin"]),
            models.Index(fields=["last_activity"]),
        ]
    
    def __str__(self):
        return self.username
    
    @property
    def tgroup_teams(self):
        return self.tgroup_data.get("teams", [])
    
    def has_tgroup_permission(self, permission: str) -> bool:
        return permission in self.tgroup_permissions
    
    def update_tgroup_data(self, data: dict):
        """Update T-Group data and permissions"""
        self.tgroup_data = data
        self.tgroup_permissions = data.get("permissions", [])
        self.tgroup_last_sync = timezone.now()
        self.save(update_fields=["tgroup_data", "tgroup_permissions", "tgroup_last_sync"])


class UserSession(models.Model):
    """Track user sessions across platforms"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    session_key = models.CharField(max_length=40, unique=True, db_index=True)
    platform = models.CharField(max_length=50, choices=[
        ("web", "Web"),
        ("windows", "Windows"),
        ("macos", "macOS"),
        ("linux", "Linux"),
        ("ps5", "PlayStation 5"),
        ("ps4", "PlayStation 4"),
        ("quest2", "Meta Quest 2"),
        ("quest3", "Meta Quest 3"),
        ("questpro", "Meta Quest Pro"),
        ("psvr2", "PlayStation VR2"),
        ("visionpro", "Apple Vision Pro"),
        ("ios", "iOS"),
        ("android", "Android"),
        ("webgl", "WebGL"),
        ("webgpu", "WebGPU"),
    ])
    device_info = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        db_table = "accounts_session"
        indexes = [
            models.Index(fields=["user", "is_active"]),
            models.Index(fields=["session_key"]),
            models.Index(fields=["expires_at"]),
        ]


class ApiToken(models.Model):
    """API tokens for service-to-service communication"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    token = models.CharField(max_length=64, unique=True, db_index=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="api_tokens", null=True, blank=True)
    scopes = models.JSONField(default=list, blank=True)  # ["read:games", "write:assets", ...]
    rate_limit = models.IntegerField(default=1000)  # requests per hour
    is_active = models.BooleanField(default=True)
    last_used = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = "accounts_api_token"
        indexes = [
            models.Index(fields=["token"]),
            models.Index(fields=["user", "is_active"]),
        ]
