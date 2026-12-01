"""
Core models for Game Platform
"""
import uuid
from django.db import models
from django.conf import settings
from django.utils import timezone


class TimeStampedModel(models.Model):
    """Abstract model with created/updated timestamps"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True
        ordering = ["-created_at"]


class GamePlatformSetting(models.Model):
    """Platform-wide settings"""
    key = models.CharField(max_length=100, unique=True, db_index=True)
    value = models.JSONField()
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "game_platform_settings"
    
    def __str__(self):
        return self.key


class PlatformCertification(models.Model):
    """Platform certification tracking"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    team_id = models.CharField(max_length=100, db_index=True)
    platform = models.CharField(max_length=50, choices=[
        ("ps5", "PlayStation 5"),
        ("ps4", "PlayStation 4"),
        ("xbox_series", "Xbox Series X/S"),
        ("switch", "Nintendo Switch"),
        ("visionpro", "Apple Vision Pro"),
        ("quest", "Meta Quest"),
    ])
    status = models.CharField(max_length=20, choices=[
        ("pending", "Pending"),
        ("in_review", "In Review"),
        ("certified", "Certified"),
        ("rejected", "Rejected"),
        ("expired", "Expired"),
    ], default="pending")
    certificate_id = models.CharField(max_length=100, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = "platform_certifications"
        unique_together = ["team_id", "platform"]
        indexes = [
            models.Index(fields=["team_id", "status"]),
            models.Index(fields=["platform", "status"]),
        ]
    
    def __str__(self):
        return f"{self.team_id} - {self.platform} - {self.status}"


class AuditLog(models.Model):
    """Audit log for important actions"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user_id = models.CharField(max_length=100, db_index=True)
    action = models.CharField(max_length=100, db_index=True)
    resource_type = models.CharField(max_length=50, db_index=True)
    resource_id = models.CharField(max_length=100, db_index=True)
    changes = models.JSONField(default=dict, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        db_table = "audit_logs"
        indexes = [
            models.Index(fields=["user_id", "created_at"]),
            models.Index(fields=["resource_type", "resource_id"]),
        ]
    
    def __str__(self):
        return f"{self.user_id} - {self.action} - {self.resource_type}:{self.resource_id}"
