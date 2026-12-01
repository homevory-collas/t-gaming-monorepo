"""
T-Group Gateway Views - API endpoints for Game Platform to interact with T-Group
"""
import logging
from typing import Dict, Any
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authentication import TokenAuthentication, SessionAuthentication
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from .client import get_gateway, TGroupGatewayError, TGroupAuthenticationError
from .serializers import (
    TGroupUserSerializer, TGroupTeamSerializer, TGroupProjectSerializer,
    NotificationSendSerializer, WebhookEventSerializer
)
from core.permissions import HasTGroupPermission

logger = logging.getLogger("gateway")


class TGroupAuthView(APIView):
    """T-Group authentication integration"""
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    
    async def post(self, request):
        """Validate T-Group token and sync user"""
        token = request.data.get("token")
        if not token:
            return Response(
                {"error": "Token required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        gateway = get_gateway()
        try:
            tgroup_user = await gateway.validate_token(token)
            if not tgroup_user:
                return Response(
                    {"error": "Invalid token"},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            
            # Sync with local user
            from services.accounts.models import User
            user, created = await User.objects.aget_or_create(
                tgroup_id=tgroup_user.id,
                defaults={
                    "username": tgroup_user.username,
                    "email": tgroup_user.email,
                    "full_name": tgroup_user.full_name,
                    "avatar_url": tgroup_user.avatar_url,
                    "tgroup_data": {
                        "teams": tgroup_user.teams,
                        "permissions": tgroup_user.permissions,
                    }
                }
            )
            
            if not created:
                # Update existing user
                user.username = tgroup_user.username
                user.email = tgroup_user.email
                user.full_name = tgroup_user.full_name
                user.avatar_url = tgroup_user.avatar_url
                user.tgroup_data = {
                    "teams": tgroup_user.teams,
                    "permissions": tgroup_user.permissions,
                }
                await user.asave()
            
            # Get/update token
            from rest_framework.authtoken.models import Token
            token_obj, _ = await Token.objects.aget_or_create(user=user)
            
            return Response({
                "user": TGroupUserSerializer(tgroup_user).data,
                "token": token_obj.key,
                "created": created,
            })
            
        except TGroupGatewayError as e:
            logger.error(f"T-Group auth error: {e}")
            return Response(
                {"error": "Authentication service unavailable"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE
            )


class TGroupUserView(APIView):
    """User management via T-Group"""
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]
    
    async def get(self, request, user_id: str = None):
        """Get user profile from T-Group"""
        gateway = get_gateway()
        
        if user_id:
            # Get specific user
            tgroup_user = await gateway.get_user(user_id)
            if not tgroup_user:
                return Response(
                    {"error": "User not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            # Get current user
            tgroup_user = await gateway.get_user_profile(request.user.tgroup_id)
            if not tgroup_user:
                return Response(
                    {"error": "User profile not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        return Response(TGroupUserSerializer(tgroup_user).data)
    
    async def post(self, request):
        """Search users"""
        query = request.data.get("q", "")
        limit = min(int(request.data.get("limit", 20)), 100)
        
        gateway = get_gateway()
        users = await gateway.search_users(query, limit)
        
        return Response({
            "results": TGroupUserSerializer(users, many=True).data,
            "count": len(users),
        })


class TGroupTeamView(APIView):
    """Team management via T-Group"""
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated, HasTGroupPermission]
    
    async def get(self, request, team_id: str = None):
        """Get teams or specific team"""
        gateway = get_gateway()
        
        if team_id:
            team = await gateway.get_team(team_id)
            if not team:
                return Response(
                    {"error": "Team not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
            return Response(TGroupTeamSerializer(team).data)
        else:
            teams = await gateway.get_teams(request.user.tgroup_id)
            return Response({
                "results": TGroupTeamSerializer(teams, many=True).data,
                "count": len(teams),
            })
    
    async def get(self, request, team_id: str):
        """Get team members"""
        gateway = get_gateway()
        members = await gateway.get_team_members(team_id)
        return Response({
            "results": TGroupUserSerializer(members, many=True).data,
            "count": len(members),
        })


class TGroupProjectView(APIView):
    """Project management via T-Group"""
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated, HasTGroupPermission]
    
    async def get(self, request, project_id: str = None):
        """Get projects or specific project"""
        gateway = get_gateway()
        team_id = request.query_params.get("team_id")
        
        if project_id:
            project = await gateway.get_project(project_id)
            if not project:
                return Response(
                    {"error": "Project not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
            return Response(TGroupProjectSerializer(project).data)
        else:
            projects = await gateway.get_projects(team_id)
            return Response({
                "results": TGroupProjectSerializer(projects, many=True).data,
                "count": len(projects),
            })


class TGroupBillingView(APIView):
    """Billing info from T-Group"""
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated, HasTGroupPermission]
    
    async def get(self, request):
        """Get subscription and usage"""
        gateway = get_gateway()
        team_id = request.query_params.get("team_id") or request.user.tgroup_team_id
        
        if not team_id:
            return Response(
                {"error": "Team ID required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        subscription = await gateway.get_subscription(team_id)
        usage = await gateway.get_usage(team_id)
        
        return Response({
            "subscription": subscription,
            "usage": usage,
        })


class TGroupNotificationView(APIView):
    """Send notifications via T-Group"""
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated, HasTGroupPermission]
    
    async def post(self, request):
        """Send notification"""
        serializer = NotificationSendSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        gateway = get_gateway()
        success = await gateway.send_notification(
            user_ids=serializer.validated_data["user_ids"],
            template=serializer.validated_data["template"],
            context=serializer.validated_data.get("context", {}),
            channels=serializer.validated_data.get("channels", ["in_app", "email"]),
        )
        
        if success:
            return Response({"status": "sent"})
        else:
            return Response(
                {"error": "Failed to send notification"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name="dispatch")
class TGroupWebhookView(APIView):
    """Receive webhooks from T-Group"""
    authentication_classes = []
    permission_classes = [AllowAny]
    
    async def post(self, request):
        """Handle T-Group webhook events"""
        gateway = get_gateway()
        
        # Verify signature
        signature = request.headers.get("X-TGroup-Signature", "")
        if not gateway.verify_webhook(request.body, signature):
            logger.warning("Invalid webhook signature")
            return Response(
                {"error": "Invalid signature"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Parse event
        serializer = WebhookEventSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        event_type = serializer.validated_data["event_type"]
        payload = serializer.validated_data["payload"]
        
        # Process event
        await self._process_event(event_type, payload)
        
        return Response({"status": "processed"})
    
    async def _process_event(self, event_type: str, payload: Dict):
        """Process webhook event"""
        logger.info(f"Processing T-Group webhook: {event_type}")
        
        if event_type == "user.created":
            await self._handle_user_created(payload)
        elif event_type == "user.updated":
            await self._handle_user_updated(payload)
        elif event_type == "user.deleted":
            await self._handle_user_deleted(payload)
        elif event_type == "team.member_added":
            await self._handle_team_member_added(payload)
        elif event_type == "team.member_removed":
            await self._handle_team_member_removed(payload)
        elif event_type == "subscription.changed":
            await self._handle_subscription_changed(payload)
        # Add more handlers as needed
    
    async def _handle_user_created(self, payload: Dict):
        from services.accounts.models import User
        user_data = payload["user"]
        await User.objects.acreate(
            tgroup_id=user_data["id"],
            username=user_data["username"],
            email=user_data["email"],
            full_name=user_data["full_name"],
            avatar_url=user_data.get("avatar_url"),
            tgroup_data=user_data,
        )
    
    async def _handle_user_updated(self, payload: Dict):
        from services.accounts.models import User
        user_data = payload["user"]
        try:
            user = await User.objects.aget(tgroup_id=user_data["id"])
            user.username = user_data["username"]
            user.email = user_data["email"]
            user.full_name = user_data["full_name"]
            user.avatar_url = user_data.get("avatar_url")
            user.tgroup_data = user_data
            await user.asave()
        except User.DoesNotExist:
            pass  # User doesn't exist in our system yet
    
    async def _handle_user_deleted(self, payload: Dict):
        from services.accounts.models import User
        user_id = payload["user_id"]
        await User.objects.filter(tgroup_id=user_id).aupdate(is_active=False)
    
    async def _handle_team_member_added(self, payload: Dict):
        # Sync team membership
        pass
    
    async def _handle_team_member_removed(self, payload: Dict):
        # Sync team membership
        pass
    
    async def _handle_subscription_changed(self, payload: Dict):
        # Update subscription status
        pass


class TGroupHealthView(APIView):
    """Health check for T-Group connectivity"""
    authentication_classes = []
    permission_classes = [AllowAny]
    
    async def get(self, request):
        gateway = get_gateway()
        health = await gateway.health_check()
        
        status_code = (
            status.HTTP_200_OK 
            if health["status"] == "healthy" 
            else status.HTTP_503_SERVICE_UNAVAILABLE
        )
        
        return Response(health, status=status_code)
