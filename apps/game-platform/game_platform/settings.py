"""
Game Platform Django Settings
Connects to T-Group APIs via Gateway without modifying T-Group
"""
import os
from pathlib import Path
import environ

# Build paths
BASE_DIR = Path(__file__).resolve().parent.parent

# Environment
env = environ.Env(
    DEBUG=(bool, False),
    ALLOWED_HOSTS=(list, ["localhost", "127.0.0.1", "0.0.0.0"]),
    CORS_ALLOWED_ORIGINS=(list, ["http://localhost:3000", "http://localhost:5173", "http://localhost:8000"]),
    DATABASE_URL=(str, f"sqlite:///{BASE_DIR}/db.sqlite3"),
    REDIS_URL=(str, "redis://localhost:6379/0"),
    SECRET_KEY=(str, "django-insecure-change-me-in-production"),
    
    # T-Group Gateway Configuration
    TGROUP_API_BASE_URL=(str, "http://localhost:8000"),
    TGROUP_API_TIMEOUT=(int, 30),
    TGROUP_API_KEY=(str, ""),
    TGROUP_WEBHOOK_SECRET=(str, ""),
    
    # Game Platform Specific
    GAME_PLATFORM_NAME=(str, "The Ninth Sky"),
    GAME_PLATFORM_VERSION=(str, "1.0.0"),
    SUPPORTED_PLATFORMS=(list, ["windows", "macos", "linux", "ps5", "ps4", "quest2", "quest3", "questpro", "psvr2", "visionpro", "ios", "android", "webgl", "webgpu"]),
)

# Read .env file
environ.Env.read_env(BASE_DIR / ".env")

# Security
SECRET_KEY = env("SECRET_KEY")
DEBUG = env("DEBUG")
ALLOWED_HOSTS = env("ALLOWED_HOSTS")

# Application definition
INSTALLED_APPS = [
    # Django core
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    
    # Third party
    "rest_framework",
    "rest_framework.authtoken",
    "corsheaders",
    "django_filters",
    "drf_spectacular",
    "django_prometheus",
    "health_check",
    "health_check.db",
    "health_check.cache",
    "health_check.storage",
    "channels",
    
    # Local apps
    "core",
    "gateway",
    "services.accounts",
    "services.games",
    "services.assets",
    "services.leaderboards",
    "services.matchmaking",
    "services.notifications",
    "services.analytics",
]

MIDDLEWARE = [
    "django_prometheus.middleware.PrometheusBeforeMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_prometheus.middleware.PrometheusAfterMiddleware",
]

ROOT_URLCONF = "game_platform.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "game_platform.wsgi.application"
ASGI_APPLICATION = "game_platform.asgi.application"

# Database
DATABASES = {
    "default": env.db("DATABASE_URL"),
    "game_data": env.db("GAME_DATA_DATABASE_URL", default=f"sqlite:///{BASE_DIR}/game_data.sqlite3"),
}

DATABASE_ROUTERS = ["core.routers.GameDataRouter"]

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# Default primary key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Custom user model
AUTH_USER_MODEL = "accounts.User"

# REST Framework
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.TokenAuthentication",
        "rest_framework.authentication.SessionAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 50,
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "core.exceptions.custom_exception_handler",
}

# DRF Spectacular (OpenAPI)
SPECTACULAR_SETTINGS = {
    "TITLE": "T-Gaming Game Platform API",
    "DESCRIPTION": "Multi-platform game platform with T-Group integration",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
    "SCHEMA_PATH_PREFIX": "/api/v1",
    "TAGS": [
        {"name": "accounts", "description": "User accounts & authentication"},
        {"name": "games", "description": "Game management & sessions"},
        {"name": "assets", "description": "3D asset management"},
        {"name": "leaderboards", "description": "Leaderboards & rankings"},
        {"name": "matchmaking", "description": "Matchmaking & lobbies"},
        {"name": "notifications", "description": "Push & in-game notifications"},
        {"name": "analytics", "description": "Game analytics & telemetry"},
        {"name": "tgroup", "description": "T-Group integration endpoints"},
    ],
}

# CORS
CORS_ALLOWED_ORIGINS = env("CORS_ALLOWED_ORIGINS")
CORS_ALLOW_CREDENTIALS = True
CORS_ALLOW_ALL_ORIGINS = DEBUG

# Channels (WebSockets)
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [env("REDIS_URL")],
        },
    },
}

# Celery
CELERY_BROKER_URL = env("REDIS_URL")
CELERY_RESULT_BACKEND = env("REDIS_URL")
CELERY_TASK_TRACK_STARTED = True
CELERY_TASK_TIME_LIMIT = 30 * 60
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "UTC"

# Cache
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": env("REDIS_URL"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
    },
    "sessions": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": env("REDIS_URL"),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        },
    },
}

SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "sessions"

# ============================================================
# T-GROUP GATEWAY CONFIGURATION
# ============================================================

TGROUP_GATEWAY = {
    "BASE_URL": env("TGROUP_API_BASE_URL"),
    "TIMEOUT": env("TGROUP_API_TIMEOUT"),
    "API_KEY": env("TGROUP_API_KEY"),
    "WEBHOOK_SECRET": env("TGROUP_WEBHOOK_SECRET"),
    
    # T-Group API Endpoints (read-only from our perspective)
    "ENDPOINTS": {
        "auth": {
            "validate_token": "/api/auth/validate/",
            "user_profile": "/api/auth/profile/",
            "permissions": "/api/auth/permissions/",
        },
        "users": {
            "list": "/api/users/",
            "detail": "/api/users/{id}/",
            "search": "/api/users/search/",
        },
        "teams": {
            "list": "/api/teams/",
            "detail": "/api/teams/{id}/",
            "members": "/api/teams/{id}/members/",
        },
        "projects": {
            "list": "/api/projects/",
            "detail": "/api/projects/{id}/",
            "members": "/api/projects/{id}/members/",
        },
        "billing": {
            "subscription": "/api/billing/subscription/",
            "usage": "/api/billing/usage/",
            "invoices": "/api/billing/invoices/",
        },
        "notifications": {
            "send": "/api/notifications/send/",
            "templates": "/api/notifications/templates/",
        },
        "audit": {
            "logs": "/api/audit/logs/",
        },
    },
    
    # Webhook events we receive from T-Group
    "WEBHOOK_EVENTS": [
        "user.created",
        "user.updated",
        "user.deleted",
        "team.member_added",
        "team.member_removed",
        "project.created",
        "project.updated",
        "subscription.changed",
        "billing.usage_updated",
    ],
}

# ============================================================
# GAME PLATFORM CONFIGURATION
# ============================================================

GAME_PLATFORM = {
    "NAME": env("GAME_PLATFORM_NAME"),
    "VERSION": env("GAME_PLATFORM_VERSION"),
    "SUPPORTED_PLATFORMS": env("SUPPORTED_PLATFORMS"),
    
    # Platform-specific configurations
    "PLATFORM_CONFIGS": {
        "ps5": {
            "requires_certification": True,
            "sdk_version": "6.00",
            "features": ["adaptive_triggers", "haptics", "3d_audio", "activities", "trophies", "game_help"],
        },
        "ps4": {
            "requires_certification": True,
            "sdk_version": "9.00",
            "features": ["share_button", "remote_play", "trophies"],
        },
        "quest2": {
            "store": "meta",
            "min_os": "v49",
            "features": ["hand_tracking", "passthrough", "guardian"],
        },
        "quest3": {
            "store": "meta",
            "min_os": "v59",
            "features": ["hand_tracking", "eye_tracking", "color_passthrough", "depth_sensor"],
        },
        "questpro": {
            "store": "meta",
            "min_os": "v59",
            "features": ["hand_tracking", "eye_tracking", "face_tracking", "color_passthrough"],
        },
        "psvr2": {
            "requires_certification": True,
            "features": ["eye_tracking", "foveated_rendering", "haptics", "adaptive_triggers", "see_through"],
        },
        "visionpro": {
            "store": "appstore",
            "min_os": "visionOS 1.0",
            "features": ["hand_tracking", "eye_tracking", "face_tracking", "passthrough", "spatial_audio", "personas"],
        },
        "webgpu": {
            "browser_support": ["chrome_113+", "edge_113+", "safari_26+"],
            "features": ["compute_shaders", "ray_tracing", "webxr"],
        },
    },
    
    # Asset pipeline
    "ASSET_PIPELINE": {
        "max_file_size_mb": 500,
        "supported_formats": ["glb", "gltf", "fbx", "obj", "usd", "usdz"],
        "auto_lod": True,
        "lod_levels": 4,
        "texture_compression": ["astc", "bc7", "etc2"],
        "generate_thumbnails": True,
    },
    
    # Multiplayer
    "MULTIPLAYER": {
        "max_players_per_match": 100,
        "supported_modes": ["p2p", "dedicated", "relay", "webrtc"],
        "netcode": "custom",  # or "netcode-for-gameobjects", "photon", "mirror"
        "cross_play": True,
        "platform_matchmaking": True,
    },
}

# ============================================================
# LOGGING & MONITORING
# ============================================================

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "json": {
            "()": "structlog.stdlib.ProcessorFormatter",
            "processor": structlog.processors.JSONRenderer(),
        },
        "console": {
            "()": "structlog.stdlib.ProcessorFormatter",
            "processor": structlog.dev.ConsoleRenderer(),
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "console",
        },
        "json_file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": BASE_DIR / "logs" / "game_platform.json",
            "maxBytes": 1024 * 1024 * 100,  # 100MB
            "backupCount": 10,
            "formatter": "json",
        },
    },
    "root": {
        "handlers": ["console", "json_file"],
        "level": "INFO",
    },
    "loggers": {
        "django": {"handlers": ["console", "json_file"], "level": "INFO", "propagate": False},
        "gateway": {"handlers": ["console", "json_file"], "level": "DEBUG", "propagate": False},
        "services": {"handlers": ["console", "json_file"], "level": "DEBUG", "propagate": False},
    },
}

import structlog
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
    ],
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

# Health checks
HEALTH_CHECK = {
    "DISK_USAGE_MAX": 90,
    "MEMORY_MIN": 100,
}

# Prometheus
PROMETHEUS_EXPORT_MIGRATIONS = False
