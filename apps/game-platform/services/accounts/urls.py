"""
URLs for Accounts service
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, UserSessionViewSet, ApiTokenViewSet, AuthViewSet

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="user")
router.register(r"sessions", UserSessionViewSet, basename="session")
router.register(r"tokens", ApiTokenViewSet, basename="token")
router.register(r"auth", AuthViewSet, basename="auth")

urlpatterns = [
    path("", include(router.urls)),
]
