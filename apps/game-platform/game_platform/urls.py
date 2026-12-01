"""
Main URL configuration for Game Platform
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

# API Router
router = DefaultRouter()

# Include app URLs
urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),
    
    # API Documentation
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
    
    # Health & Metrics
    path("health/", include("health_check.urls")),
    path("metrics/", include("django_prometheus.urls")),
    
    # T-Group Gateway
    path("api/v1/tgroup/", include("gateway.urls")),
    
    # Core Services
    path("api/v1/accounts/", include("services.accounts.urls")),
    path("api/v1/games/", include("services.games.urls")),
    path("api/v1/assets/", include("services.assets.urls")),
    path("api/v1/leaderboards/", include("services.leaderboards.urls")),
    path("api/v1/matchmaking/", include("services.matchmaking.urls")),
    path("api/v1/notifications/", include("services.notifications.urls")),
    path("api/v1/analytics/", include("services.analytics.urls")),
    
    # Auth (DRF)
    path("api/auth/", include("rest_framework.urls")),
]

# Debug toolbar
if settings.DEBUG:
    import debug_toolbar
    urlpatterns = [
        path("__debug__/", include(debug_toolbar.urls)),
    ] + urlpatterns

# Static/Media files
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
