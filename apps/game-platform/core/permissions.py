"""
Custom permissions for Game Platform
"""
from rest_framework import permissions


class HasTGroupPermission(permissions.BasePermission):
    """
    Check if user has required T-Group permissions
    """
    message = "Insufficient T-Group permissions"
    
    # Permission mapping
    REQUIRED_PERMISSIONS = {
        "teams": ["team:read"],
        "projects": ["project:read"],
        "billing": ["billing:read"],
        "notifications": ["notification:send"],
        "admin": ["admin:access"],
    }
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Superusers have all permissions
        if request.user.is_superuser:
            return True
        
        # Check T-Group permissions from user's tgroup_data
        tgroup_perms = getattr(request.user, "tgroup_permissions", [])
        tgroup_data = getattr(request.user, "tgroup_data", {})
        
        # Also check permissions stored in tgroup_data
        if "permissions" in tgroup_data:
            tgroup_perms.extend(tgroup_data["permissions"])
        
        # Determine required permission based on view
        required = self._get_required_permission(view)
        if not required:
            return True  # No specific permission required
        
        return required in tgroup_perms
    
    def _get_required_permission(self, view):
        """Map view to required permission"""
        view_name = view.__class__.__name__.lower()
        
        if "team" in view_name:
            return "team:read"
        elif "project" in view_name:
            return "project:read"
        elif "billing" in view_name:
            return "billing:read"
        elif "notification" in view_name:
            return "notification:send"
        elif "admin" in view_name:
            return "admin:access"
        
        return None


class IsGamePlatformAdmin(permissions.BasePermission):
    """Check if user is a Game Platform admin"""
    message = "Game Platform admin access required"
    
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated 
            and (request.user.is_superuser or request.user.is_game_admin)
        )


class IsGameOwner(permissions.BasePermission):
    """Check if user owns the game"""
    message = "Game ownership required"
    
    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser:
            return True
        return obj.owner_id == request.user.id or request.user.id in obj.team_member_ids


class CanManageAssets(permissions.BasePermission):
    """Check if user can manage game assets"""
    message = "Asset management permission required"
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        
        # Check T-Group permission
        tgroup_perms = getattr(request.user, "tgroup_permissions", [])
        return "asset:manage" in tgroup_perms


class IsPlatformCertified(permissions.BasePermission):
    """Check if user's team has platform certification"""
    message = "Platform certification required"
    
    PLATFORM_CERTS = {
        "ps5": "platform:ps5:certified",
        "ps4": "platform:ps4:certified",
        "xbox": "platform:xbox:certified",
        "switch": "platform:switch:certified",
        "visionpro": "platform:visionpro:certified",
    }
    
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        if request.user.is_superuser:
            return True
        
        platform = getattr(view, "required_platform", None)
        if not platform:
            return True
        
        required_cert = self.PLATFORM_CERTS.get(platform)
        if not required_cert:
            return True
        
        tgroup_perms = getattr(request.user, "tgroup_permissions", [])
        return required_cert in tgroup_perms
