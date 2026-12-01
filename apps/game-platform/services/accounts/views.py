"""
Views for Accounts service
"""
from rest_framework import status, viewsets, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authentication import TokenAuthentication, SessionAuthentication
from django.contrib.auth import authenticate
from django.utils import timezone

from .models import User, UserSession, ApiToken
from .serializers import (
    UserSerializer, UserCreateSerializer, UserUpdateSerializer,
    UserSessionSerializer, ApiTokenSerializer, ApiTokenCreateSerializer
)
from core.permissions import IsGamePlatformAdmin


class UserViewSet(viewsets.ModelViewSet):
    """User management"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        elif self.action in ["update", "partial_update"]:
            return UserUpdateSerializer
        return UserSerializer
    
    def get_queryset(self):
        if self.request.user.is_superuser or self.request.user.is_game_admin:
            return User.objects.all()
        return User.objects.filter(id=self.request.user.id)
    
    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def me(self, request):
        """Get current user profile"""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=["patch"], permission_classes=[IsAuthenticated])
    def update_me(self, request):
        """Update current user profile"""
        serializer = UserUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(UserSerializer(request.user).data)
    
    @action(detail=False, methods=["get"], permission_classes=[IsAuthenticated])
    def sessions(self, request):
        """Get active sessions for current user"""
        sessions = UserSession.objects.filter(user=request.user, is_active=True)
        serializer = UserSessionSerializer(sessions, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=["post"], permission_classes=[IsAuthenticated, IsGamePlatformAdmin])
    def sync_tgroup(self, request, pk=None):
        """Manually sync user with T-Group"""
        user = self.get_object()
        from gateway.client import get_gateway
        import asyncio
        
        gateway = get_gateway()
        tgroup_user = asyncio.run(gateway.get_user_profile(user.tgroup_id))
        
        if tgroup_user:
            user.update_tgroup_data({
                "teams": tgroup_user.teams,
                "permissions": tgroup_user.permissions,
            })
            return Response({"status": "synced"})
        else:
            return Response(
                {"error": "Failed to sync with T-Group"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )


class UserSessionViewSet(viewsets.ReadOnlyModelViewSet):
    """User session management"""
    queryset = UserSession.objects.all()
    serializer_class = UserSessionSerializer
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.is_superuser:
            return UserSession.objects.all()
        return UserSession.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=["post"])
    def revoke(self, request, pk=None):
        """Revoke a session"""
        session = self.get_object()
        session.is_active = False
        session.save(update_fields=["is_active"])
        return Response({"status": "revoked"})


class ApiTokenViewSet(viewsets.ModelViewSet):
    """API token management"""
    queryset = ApiToken.objects.all()
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == "create":
            return ApiTokenCreateSerializer
        return ApiTokenSerializer
    
    def get_queryset(self):
        if self.request.user.is_superuser:
            return ApiToken.objects.all()
        return ApiToken.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        import secrets
        token = secrets.token_urlsafe(32)
        serializer.save(user=self.request.user, token=token)
    
    @action(detail=True, methods=["post"])
    def regenerate(self, request, pk=None):
        """Regenerate token"""
        import secrets
        api_token = self.get_object()
        api_token.token = secrets.token_urlsafe(32)
        api_token.save(update_fields=["token"])
        return Response(ApiTokenSerializer(api_token).data)


class AuthViewSet(viewsets.GenericViewSet):
    """Authentication endpoints"""
    authentication_classes = []
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=["post"])
    def login(self, request):
        """Login with username/password"""
        username = request.data.get("username")
        password = request.data.get("password")
        
        if not username or not password:
            return Response(
                {"error": "Username and password required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = authenticate(request, username=username, password=password)
        if not user:
            return Response(
                {"error": "Invalid credentials"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        if not user.is_active:
            return Response(
                {"error": "Account disabled"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Update last login
        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])
        
        # Create/get token
        from rest_framework.authtoken.models import Token
        token, _ = Token.objects.get_or_create(user=user)
        
        # Create session
        import uuid
        session_key = str(uuid.uuid4())
        UserSession.objects.create(
            user=user,
            session_key=session_key,
            platform=request.data.get("platform", "web"),
            device_info=request.data.get("device_info", {}),
            ip_address=request.META.get("REMOTE_ADDR"),
            user_agent=request.META.get("HTTP_USER_AGENT", ""),
            expires_at=timezone.now() + timezone.timedelta(days=30),
        )
        
        return Response({
            "user": UserSerializer(user).data,
            "token": token.key,
            "session_key": session_key,
        })
    
    @action(detail=False, methods=["post"], permission_classes=[IsAuthenticated])
    def logout(self, request):
        """Logout and revoke token/session"""
        # Revoke token
        request.auth.delete() if request.auth else None
        
        # Revoke session
        session_key = request.data.get("session_key")
        if session_key:
            UserSession.objects.filter(session_key=session_key).update(is_active=False)
        
        return Response({"status": "logged_out"})
    
    @action(detail=False, methods=["post"])
    def tgroup_login(self, request):
        """Login with T-Group token"""
        from gateway.client import get_gateway
        import asyncio
        
        token = request.data.get("token")
        if not token:
            return Response(
                {"error": "T-Group token required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        gateway = get_gateway()
        tgroup_user = asyncio.run(gateway.validate_token(token))
        
        if not tgroup_user:
            return Response(
                {"error": "Invalid T-Group token"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Get or create user
        user, created = User.objects.get_or_create(
            tgroup_id=tgroup_user.id,
            defaults={
                "username": tgroup_user.username,
                "email": tgroup_user.email,
                "full_name": tgroup_user.full_name,
                "avatar_url": tgroup_user.avatar_url or "",
                "tgroup_data": {
                    "teams": tgroup_user.teams,
                    "permissions": tgroup_user.permissions,
                },
                "tgroup_permissions": tgroup_user.permissions,
            }
        )
        
        if not created:
            # Update existing
            user.username = tgroup_user.username
            user.email = tgroup_user.email
            user.full_name = tgroup_user.full_name
            user.avatar_url = tgroup_user.avatar_url or ""
            user.tgroup_data = {
                "teams": tgroup_user.teams,
                "permissions": tgroup_user.permissions,
            }
            user.tgroup_permissions = tgroup_user.permissions
            user.save()
        
        # Create token
        from rest_framework.authtoken.models import Token
        auth_token, _ = Token.objects.get_or_create(user=user)
        
        return Response({
            "user": UserSerializer(user).data,
            "token": auth_token.key,
            "created": created,
        })
