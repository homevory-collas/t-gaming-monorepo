"""
Games service models
"""
import uuid
from django.db import models
from django.conf import settings
from core.models import TimeStampedModel


class Game(TimeStampedModel):
    """Game/Project model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic info
    name = models.CharField(max_length=200, db_index=True)
    slug = models.SlugField(max_length=200, unique=True, db_index=True)
    description = models.TextField()
    short_description = models.CharField(max_length=500, blank=True)
    
    # Ownership
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_games")
    team_id = models.CharField(max_length=100, db_index=True, blank=True)  # T-Group team ID
    
    # Platform targeting
    TARGET_PLATFORMS = [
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
    ]
    target_platforms = models.JSONField(default=list)  # List of platform keys
    
    # Engine
    ENGINE_CHOICES = [
        ("unity", "Unity"),
        ("godot", "Godot"),
        ("unreal", "Unreal Engine"),
        ("custom", "Custom Engine"),
        ("web", "Web (Three.js/React Three Fiber)"),
        ("rust", "Rust (Bevy/Custom)"),
    ]
    engine = models.CharField(max_length=20, choices=ENGINE_CHOICES, default="unity")
    engine_version = models.CharField(max_length=50, blank=True)
    
    # Status
    STATUS_CHOICES = [
        ("concept", "Concept"),
        ("pre_production", "Pre-Production"),
        ("production", "Production"),
        ("alpha", "Alpha"),
        ("beta", "Beta"),
        ("released", "Released"),
        ("live_ops", "Live Operations"),
        ("archived", "Archived"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="concept")
    
    # Release
    release_date = models.DateTimeField(null=True, blank=True)
    version = models.CharField(max_length=50, default="0.1.0")
    
    # Media
    cover_image = models.ImageField(upload_to="games/covers/", blank=True)
    trailer_url = models.URLField(blank=True)
    screenshots = models.JSONField(default=list)  # List of image URLs
    
    # Settings
    is_multiplayer = models.BooleanField(default=False)
    max_players = models.IntegerField(default=1)
    supported_languages = models.JSONField(default=list)
    
    # Monetization
    MONETIZATION_CHOICES = [
        ("premium", "Premium (Buy-to-Play)"),
        ("free_to_play", "Free-to-Play"),
        ("subscription", "Subscription"),
        ("dlc", "DLC/Expansions"),
    ]
    monetization = models.CharField(max_length=20, choices=MONETIZATION_CHOICES, default="premium")
    price_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Metadata
    tags = models.JSONField(default=list)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = "games_game"
        indexes = [
            models.Index(fields=["owner", "status"]),
            models.Index(fields=["team_id", "status"]),
            models.Index(fields=["slug"]),
        ]
    
    def __str__(self):
        return self.name


class GameBuild(TimeStampedModel):
    """Game build/version for a specific platform"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="builds")
    
    version = models.CharField(max_length=50)
    platform = models.CharField(max_length=20, choices=Game.TARGET_PLATFORMS)
    build_number = models.IntegerField()
    
    # Artifacts
    artifact_url = models.URLField()
    artifact_size_mb = models.IntegerField()
    artifact_hash = models.CharField(max_length=64)  # SHA256
    
    # Build info
    commit_hash = models.CharField(max_length=40, blank=True)
    branch = models.CharField(max_length=100, blank=True)
    build_config = models.JSONField(default=dict, blank=True)
    
    # Status
    STATUS_CHOICES = [
        ("building", "Building"),
        ("ready", "Ready"),
        ("testing", "Testing"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("deployed", "Deployed"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="building")
    
    # Platform-specific
    certification_status = models.CharField(max_length=20, blank=True)
    store_url = models.URLField(blank=True)
    
    class Meta:
        db_table = "games_build"
        unique_together = ["game", "platform", "version", "build_number"]
        indexes = [
            models.Index(fields=["game", "platform", "status"]),
        ]
    
    def __str__(self):
        return f"{self.game.name} - {self.platform} - v{self.version} ({self.build_number})"


class GameSession(TimeStampedModel):
    """Active game session"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="sessions")
    build = models.ForeignKey(GameBuild, on_delete=models.SET_NULL, null=True, related_name="sessions")
    
    # Session info
    session_id = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=200, blank=True)
    max_players = models.IntegerField(default=4)
    
    # Status
    STATUS_CHOICES = [
        ("waiting", "Waiting for Players"),
        ("starting", "Starting"),
        ("active", "Active"),
        ("paused", "Paused"),
        ("ended", "Ended"),
        ("crashed", "Crashed"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="waiting")
    
    # Server
    server_id = models.CharField(max_length=100, blank=True)
    server_region = models.CharField(max_length=50, blank=True)
    connection_info = models.JSONField(default=dict, blank=True)  # IP, port, tokens
    
    # Players
    players = models.JSONField(default=list)  # List of {user_id, team, role, joined_at}
    
    # Timing
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = "games_session"
        indexes = [
            models.Index(fields=["game", "status"]),
            models.Index(fields=["session_id"]),
        ]
