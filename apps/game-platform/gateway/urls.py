"""
URLs for T-Group Gateway
"""
from django.urls import path
from .views import (
    TGroupAuthView,
    TGroupUserView,
    TGroupTeamView,
    TGroupProjectView,
    TGroupBillingView,
    TGroupNotificationView,
    TGroupWebhookView,
    TGroupHealthView,
)

urlpatterns = [
    # Authentication
    path("auth/validate/", TGroupAuthView.as_view(), name="tgroup-auth-validate"),
    
    # Users
    path("users/", TGroupUserView.as_view(), name="tgroup-user-list"),
    path("users/<str:user_id>/", TGroupUserView.as_view(), name="tgroup-user-detail"),
    path("users/search/", TGroupUserView.as_view(), name="tgroup-user-search"),
    
    # Teams
    path("teams/", TGroupTeamView.as_view(), name="tgroup-team-list"),
    path("teams/<str:team_id>/", TGroupTeamView.as_view(), name="tgroup-team-detail"),
    path("teams/<str:team_id>/members/", TGroupTeamView.as_view(), name="tgroup-team-members"),
    
    # Projects
    path("projects/", TGroupProjectView.as_view(), name="tgroup-project-list"),
    path("projects/<str:project_id>/", TGroupProjectView.as_view(), name="tgroup-project-detail"),
    
    # Billing
    path("billing/", TGroupBillingView.as_view(), name="tgroup-billing"),
    
    # Notifications
    path("notifications/send/", TGroupNotificationView.as_view(), name="tgroup-notification-send"),
    
    # Webhooks
    path("webhooks/", TGroupWebhookView.as_view(), name="tgroup-webhook"),
    
    # Health
    path("health/", TGroupHealthView.as_view(), name="tgroup-health"),
]
