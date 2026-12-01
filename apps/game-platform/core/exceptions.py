"""
Custom exceptions and error handlers
"""
import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError, PermissionDenied
from django.db import IntegrityError
from gateway.client import TGroupGatewayError, TGroupAuthenticationError, TGroupNotFoundError

logger = logging.getLogger("core.exceptions")


class GamePlatformException(Exception):
    """Base exception for Game Platform"""
    def __init__(self, message: str, code: str = None, status_code: int = status.HTTP_400_BAD_REQUEST, details: dict = None):
        self.message = message
        self.code = code or "GAME_PLATFORM_ERROR"
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


class PlatformNotSupportedError(GamePlatformException):
    def __init__(self, platform: str):
        super().__init__(
            f"Platform '{platform}' is not supported",
            code="PLATFORM_NOT_SUPPORTED",
            status_code=status.HTTP_400_BAD_REQUEST,
            details={"platform": platform}
        )


class CertificationRequiredError(GamePlatformException):
    def __init__(self, platform: str):
        super().__init__(
            f"Platform '{platform}' requires certification",
            code="CERTIFICATION_REQUIRED",
            status_code=status.HTTP_403_FORBIDDEN,
            details={"platform": platform}
        )


class AssetTooLargeError(GamePlatformException):
    def __init__(self, size_mb: int, max_mb: int):
        super().__init__(
            f"Asset size {size_mb}MB exceeds maximum {max_mb}MB",
            code="ASSET_TOO_LARGE",
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            details={"size_mb": size_mb, "max_mb": max_mb}
        )


class MatchmakingError(GamePlatformException):
    def __init__(self, message: str, code: str = "MATCHMAKING_ERROR"):
        super().__init__(message, code=code, status_code=status.HTTP_409_CONFLICT)


def custom_exception_handler(exc, context):
    """Custom DRF exception handler with structured error responses"""
    
    # Handle our custom exceptions
    if isinstance(exc, GamePlatformException):
        return Response({
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            }
        }, status=exc.status_code)
    
    # Handle T-Group gateway errors
    if isinstance(exc, TGroupAuthenticationError):
        return Response({
            "error": {
                "code": "TGROUP_AUTH_ERROR",
                "message": "T-Group authentication failed",
                "details": {"status_code": exc.status_code},
            }
        }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    
    if isinstance(exc, TGroupNotFoundError):
        return Response({
            "error": {
                "code": "TGROUP_NOT_FOUND",
                "message": "Resource not found in T-Group",
                "details": {},
            }
        }, status=status.HTTP_404_NOT_FOUND)
    
    if isinstance(exc, TGroupGatewayError):
        return Response({
            "error": {
                "code": "TGROUP_GATEWAY_ERROR",
                "message": "T-Group service unavailable",
                "details": {"status_code": exc.status_code},
            }
        }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
    
    # Handle Django exceptions
    if isinstance(exc, ValidationError):
        return Response({
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Validation failed",
                "details": exc.message_dict if hasattr(exc, "message_dict") else {"non_field_errors": exc.messages},
            }
        }, status=status.HTTP_400_BAD_REQUEST)
    
    if isinstance(exc, PermissionDenied):
        return Response({
            "error": {
                "code": "PERMISSION_DENIED",
                "message": str(exc),
                "details": {},
            }
        }, status=status.HTTP_403_FORBIDDEN)
    
    if isinstance(exc, IntegrityError):
        return Response({
            "error": {
                "code": "INTEGRITY_ERROR",
                "message": "Database integrity error",
                "details": {"constraint": str(exc)},
            }
        }, status=status.HTTP_409_CONFLICT)
    
    # Let DRF handle the rest
    response = exception_handler(exc, context)
    
    if response is not None:
        # Standardize error format
        if isinstance(response.data, dict) and "detail" in response.data:
            response.data = {
                "error": {
                    "code": "API_ERROR",
                    "message": response.data["detail"],
                    "details": {},
                }
            }
        elif isinstance(response.data, dict):
            # Convert field errors
            details = {}
            for field, errors in response.data.items():
                if isinstance(errors, list):
                    details[field] = errors
                else:
                    details[field] = [str(errors)]
            
            response.data = {
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": "Validation failed",
                    "details": details,
                }
            }
    
    return response
