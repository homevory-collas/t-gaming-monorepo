"""
T-Group API Gateway Client
Connects to T-Group APIs read-only - does NOT modify T-Group code
"""
import httpx
import logging
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger("gateway")


@dataclass
class TGroupUser:
    """User data from T-Group"""
    id: str
    username: str
    email: str
    full_name: str
    avatar_url: Optional[str] = None
    teams: List[Dict] = None
    permissions: List[str] = None
    is_active: bool = True


@dataclass
class TGroupTeam:
    """Team data from T-Group"""
    id: str
    name: str
    slug: str
    description: str
    members: List[Dict] = None
    projects: List[Dict] = None


@dataclass
class TGroupProject:
    """Project data from T-Group"""
    id: str
    name: str
    slug: str
    description: str
    team_id: str
    status: str
    settings: Dict = None


class TGroupGatewayError(Exception):
    """Base exception for T-Group gateway errors"""
    def __init__(self, message: str, status_code: int = None, response: dict = None):
        self.message = message
        self.status_code = status_code
        self.response = response
        super().__init__(message)


class TGroupAuthenticationError(TGroupGatewayError):
    """Authentication/authorization error from T-Group"""
    pass


class TGroupNotFoundError(TGroupGatewayError):
    """Resource not found in T-Group"""
    pass


class TGroupGateway:
    """
    Async HTTP client for T-Group API
    Read-only access to T-Group resources
    """
    
    def __init__(self):
        self.base_url = settings.TGROUP_GATEWAY["BASE_URL"].rstrip("/")
        self.timeout = settings.TGROUP_GATEWAY["TIMEOUT"]
        self.api_key = settings.TGROUP_GATEWAY["API_KEY"]
        self.webhook_secret = settings.TGROUP_GATEWAY["WEBHOOK_SECRET"]
        self.endpoints = settings.TGROUP_GATEWAY["ENDPOINTS"]
        
        # HTTP client with connection pooling
        self._client: Optional[httpx.AsyncClient] = None
    
    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "User-Agent": f"T-Gaming-GamePlatform/{settings.GAME_PLATFORM['VERSION']}",
                },
                limits=httpx.Limits(max_connections=100, max_keepalive_connections=20),
            )
        return self._client
    
    async def close(self):
        if self._client and not self._client.is_closed:
            await self._client.aclose()
    
    def _get_cache_key(self, prefix: str, *args) -> str:
        return f"tgroup:{prefix}:{':'.join(str(a) for a in args)}"
    
    async def _request(
        self, 
        method: str, 
        endpoint: str, 
        params: Dict = None, 
        json: Dict = None,
        use_cache: bool = True,
        cache_ttl: int = 300
    ) -> Dict[str, Any]:
        """Make HTTP request with caching and error handling"""
        cache_key = self._get_cache_key(method, endpoint, str(params))
        
        # Try cache for GET requests
        if method == "GET" and use_cache:
            cached = cache.get(cache_key)
            if cached:
                logger.debug(f"Cache hit: {cache_key}")
                return cached
        
        try:
            response = await self.client.request(method, endpoint, params=params, json=json)
            
            if response.status_code == 401:
                raise TGroupAuthenticationError(
                    "Invalid or expired T-Group API key",
                    status_code=401,
                    response=response.json() if response.content else None
                )
            elif response.status_code == 403:
                raise TGroupAuthenticationError(
                    "Insufficient permissions for T-Group resource",
                    status_code=403,
                    response=response.json() if response.content else None
                )
            elif response.status_code == 404:
                raise TGroupNotFoundError(
                    f"Resource not found: {endpoint}",
                    status_code=404,
                    response=response.json() if response.content else None
                )
            elif response.status_code >= 400:
                raise TGroupGatewayError(
                    f"T-Group API error: {response.status_code}",
                    status_code=response.status_code,
                    response=response.json() if response.content else None
                )
            
            data = response.json()
            
            # Cache successful GET responses
            if method == "GET" and use_cache:
                cache.set(cache_key, data, cache_ttl)
            
            return data
            
        except httpx.TimeoutException:
            raise TGroupGatewayError("T-Group API timeout", status_code=408)
        except httpx.ConnectError:
            raise TGroupGatewayError("Cannot connect to T-Group API", status_code=503)
    
    # ============================================================
    # AUTHENTICATION
    # ============================================================
    
    async def validate_token(self, token: str) -> Optional[TGroupUser]:
        """Validate a T-Group access token"""
        try:
            data = await self._request(
                "POST",
                self.endpoints["auth"]["validate_token"],
                json={"token": token},
                use_cache=False
            )
            return TGroupUser(**data["user"])
        except TGroupAuthenticationError:
            return None
        except TGroupGatewayError as e:
            logger.error(f"Token validation failed: {e}")
            return None
    
    async def get_user_profile(self, user_id: str) -> Optional[TGroupUser]:
        """Get user profile from T-Group"""
        endpoint = self.endpoints["auth"]["user_profile"].replace("{id}", user_id)
        try:
            data = await self._request("GET", endpoint)
            return TGroupUser(**data)
        except TGroupNotFoundError:
            return None
    
    async def get_user_permissions(self, user_id: str) -> List[str]:
        """Get user permissions from T-Group"""
        endpoint = self.endpoints["auth"]["permissions"].replace("{id}", user_id)
        try:
            data = await self._request("GET", endpoint)
            return data.get("permissions", [])
        except TGroupGatewayError:
            return []
    
    # ============================================================
    # USERS
    # ============================================================
    
    async def search_users(self, query: str, limit: int = 20) -> List[TGroupUser]:
        """Search users in T-Group"""
        try:
            data = await self._request(
                "GET",
                self.endpoints["users"]["search"],
                params={"q": query, "limit": limit}
            )
            return [TGroupUser(**u) for u in data.get("results", [])]
        except TGroupGatewayError as e:
            logger.error(f"User search failed: {e}")
            return []
    
    async def get_user(self, user_id: str) -> Optional[TGroupUser]:
        """Get user by ID"""
        endpoint = self.endpoints["users"]["detail"].replace("{id}", user_id)
        try:
            data = await self._request("GET", endpoint)
            return TGroupUser(**data)
        except TGroupNotFoundError:
            return None
    
    # ============================================================
    # TEAMS
    # ============================================================
    
    async def get_teams(self, user_id: str = None) -> List[TGroupTeam]:
        """Get teams (optionally filtered by user membership)"""
        params = {"user_id": user_id} if user_id else {}
        try:
            data = await self._request("GET", self.endpoints["teams"]["list"], params=params)
            return [TGroupTeam(**t) for t in data.get("results", [])]
        except TGroupGatewayError as e:
            logger.error(f"Get teams failed: {e}")
            return []
    
    async def get_team(self, team_id: str) -> Optional[TGroupTeam]:
        """Get team by ID with members"""
        endpoint = self.endpoints["teams"]["detail"].replace("{id}", team_id)
        try:
            data = await self._request("GET", endpoint)
            return TGroupTeam(**data)
        except TGroupNotFoundError:
            return None
    
    async def get_team_members(self, team_id: str) -> List[TGroupUser]:
        """Get team members"""
        endpoint = self.endpoints["teams"]["members"].replace("{id}", team_id)
        try:
            data = await self._request("GET", endpoint)
            return [TGroupUser(**u) for u in data.get("results", [])]
        except TGroupGatewayError as e:
            logger.error(f"Get team members failed: {e}")
            return []
    
    # ============================================================
    # PROJECTS
    # ============================================================
    
    async def get_projects(self, team_id: str = None) -> List[TGroupProject]:
        """Get projects (optionally filtered by team)"""
        params = {"team_id": team_id} if team_id else {}
        try:
            data = await self._request("GET", self.endpoints["projects"]["list"], params=params)
            return [TGroupProject(**p) for p in data.get("results", [])]
        except TGroupGatewayError as e:
            logger.error(f"Get projects failed: {e}")
            return []
    
    async def get_project(self, project_id: str) -> Optional[TGroupProject]:
        """Get project by ID"""
        endpoint = self.endpoints["projects"]["detail"].replace("{id}", project_id)
        try:
            data = await self._request("GET", endpoint)
            return TGroupProject(**data)
        except TGroupNotFoundError:
            return None
    
    # ============================================================
    # BILLING
    # ============================================================
    
    async def get_subscription(self, team_id: str) -> Optional[Dict]:
        """Get team subscription status"""
        endpoint = self.endpoints["billing"]["subscription"]
        try:
            data = await self._request("GET", endpoint, params={"team_id": team_id})
            return data
        except TGroupGatewayError:
            return None
    
    async def get_usage(self, team_id: str) -> Optional[Dict]:
        """Get team usage metrics"""
        endpoint = self.endpoints["billing"]["usage"]
        try:
            data = await self._request("GET", endpoint, params={"team_id": team_id})
            return data
        except TGroupGatewayError:
            return None
    
    # ============================================================
    # NOTIFICATIONS
    # ============================================================
    
    async def send_notification(
        self, 
        user_ids: List[str], 
        template: str, 
        context: Dict = None,
        channels: List[str] = None
    ) -> bool:
        """Send notification via T-Group notification service"""
        try:
            await self._request(
                "POST",
                self.endpoints["notifications"]["send"],
                json={
                    "user_ids": user_ids,
                    "template": template,
                    "context": context or {},
                    "channels": channels or ["in_app", "email"],
                },
                use_cache=False
            )
            return True
        except TGroupGatewayError as e:
            logger.error(f"Send notification failed: {e}")
            return False
    
    # ============================================================
    # WEBHOOK VALIDATION
    # ============================================================
    
    def verify_webhook(self, payload: bytes, signature: str) -> bool:
        """Verify webhook signature from T-Group"""
        import hmac
        import hashlib
        
        if not self.webhook_secret:
            logger.warning("Webhook secret not configured")
            return False
        
        expected = hmac.new(
            self.webhook_secret.encode(),
            payload,
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(f"sha256={expected}", signature)
    
    # ============================================================
    # HEALTH CHECK
    # ============================================================
    
    async def health_check(self) -> Dict[str, Any]:
        """Check T-Group API connectivity"""
        try:
            # Try a simple endpoint
            await self._request("GET", "/health/", use_cache=False)
            return {"status": "healthy", "base_url": self.base_url}
        except Exception as e:
            return {"status": "unhealthy", "error": str(e), "base_url": self.base_url}


# Singleton instance
_gateway_instance: Optional[TGroupGateway] = None


def get_gateway() -> TGroupGateway:
    """Get singleton gateway instance"""
    global _gateway_instance
    if _gateway_instance is None:
        _gateway_instance = TGroupGateway()
    return _gateway_instance


async def close_gateway():
    """Close gateway connections"""
    global _gateway_instance
    if _gateway_instance:
        await _gateway_instance.close()
        _gateway_instance = None
