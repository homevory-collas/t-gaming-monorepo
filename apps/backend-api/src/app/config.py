"""Application configuration with Azure integration."""

from functools import lru_cache
from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
import os


class AzureSettings(BaseSettings):
    """Azure-specific configuration."""
    model_config = SettingsConfigDict(env_prefix="AZURE_", extra="ignore")

    KEY_VAULT_URL: Optional[str] = Field(default=None)
    KEY_VAULT_TENANT_ID: Optional[str] = Field(default=None)
    STORAGE_ACCOUNT_NAME: Optional[str] = Field(default=None)
    STORAGE_CONNECTION_STRING: Optional[str] = Field(default=None)
    STORAGE_CONTAINER_MODELS: str = Field(default="models")
    STORAGE_CONTAINER_ASSETS: str = Field(default="assets")
    STORAGE_CONTAINER_LOGS: str = Field(default="logs")
    EVENT_HUBS_NAMESPACE: Optional[str] = Field(default=None)
    EVENT_HUBS_CONNECTION_STRING: Optional[str] = Field(default=None)
    EVENT_HUBS_TOPIC_MARKET: str = Field(default="market-data")
    EVENT_HUBS_TOPIC_ORDERS: str = Field(default="order-events")
    EVENT_HUBS_TOPIC_TRADES: str = Field(default="trade-events")
    COSMOS_ENDPOINT: Optional[str] = Field(default=None)
    COSMOS_KEY: Optional[str] = Field(default=None)
    COSMOS_DATABASE: str = Field(default="tgaming")
    APP_INSIGHTS_CONNECTION_STRING: Optional[str] = Field(default=None)
    USE_MANAGED_IDENTITY: bool = Field(default=True)
    CLIENT_ID: Optional[str] = Field(default=None)


class Settings(BaseSettings):
    """Application settings loaded from environment variables and Azure Key Vault."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
        secrets_dir="/run/secrets",
    )

    ENVIRONMENT: str = Field(default="development")
    APP_NAME: str = Field(default="T-Gaming Trading API")
    APP_VERSION: str = Field(default="1.0.0")
    DEBUG: bool = Field(default=True)
    LOG_LEVEL: str = Field(default="INFO")
    API_V1_PREFIX: str = Field(default="/api/v1")

    HOST: str = Field(default="0.0.0.0")
    PORT: int = Field(default=8000)
    WORKERS: int = Field(default=4)
    TIMEOUT: int = Field(default=120)
    KEEP_ALIVE: int = Field(default=5)

    DATABASE_URL: str = Field(default="postgresql+asyncpg://user:pass@localhost:5432/tgaming")
    DATABASE_POOL_SIZE: int = Field(default=20)
    DATABASE_MAX_OVERFLOW: int = Field(default=10)
    DATABASE_POOL_TIMEOUT: int = Field(default=30)
    DATABASE_POOL_RECYCLE: int = Field(default=3600)
    DATABASE_ECHO: bool = Field(default=False)

    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    REDIS_MAX_CONNECTIONS: int = Field(default=50)
    REDIS_SOCKET_TIMEOUT: int = Field(default=5)
    REDIS_SOCKET_CONNECT_TIMEOUT: int = Field(default=5)
    REDIS_RETRY_ON_TIMEOUT: bool = Field(default=True)
    REDIS_DECODE_RESPONSES: bool = Field(default=True)
    REDIS_SSL: bool = Field(default=False)

    EVENT_HUBS_CONNECTION_STRING: Optional[str] = Field(default=None)
    KAFKA_BOOTSTRAP_SERVERS: str = Field(default="localhost:9092")
    KAFKA_CONSUMER_GROUP: str = Field(default="tgaming-api")
    KAFKA_AUTO_OFFSET_RESET: str = Field(default="latest")
    KAFKA_ENABLE_AUTO_COMMIT: bool = Field(default=True)
    KAFKA_TOPIC_MARKET_TICKS: str = Field(default="market.ticks")
    KAFKA_TOPIC_ORDER_EVENTS: str = Field(default="order.events")
    KAFKA_TOPIC_TRADE_EVENTS: str = Field(default="trade.events")
    KAFKA_TOPIC_SETTLEMENT_EVENTS: str = Field(default="settlement.events")

    CELERY_BROKER_URL: str = Field(default="redis://localhost:6379/1")
    CELERY_RESULT_BACKEND: str = Field(default="redis://localhost:6379/2")
    CELERY_TASK_SERIALIZER: str = Field(default="json")
    CELERY_RESULT_SERIALIZER: str = Field(default="json")
    CELERY_ACCEPT_CONTENT: List[str] = Field(default=["json"])
    CELERY_TIMEZONE: str = Field(default="UTC")
    CELERY_ENABLE_UTC: bool = Field(default=True)
    CELERY_TASK_TRACK_STARTED: bool = Field(default=True)
    CELERY_TASK_TIME_LIMIT: int = Field(default=300)
    CELERY_TASK_SOFT_TIME_LIMIT: int = Field(default=240)
    CELERY_WORKER_PREFETCH_MULTIPLIER: int = Field(default=4)
    CELERY_WORKER_MAX_TASKS_PER_CHILD: int = Field(default=1000)

    SECRET_KEY: str = Field(default="")
    ALGORITHM: str = Field(default="HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7)
    PASSWORD_RESET_TOKEN_EXPIRE_HOURS: int = Field(default=1)
    EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS: int = Field(default=24)
    BCRYPT_ROUNDS: int = Field(default=12)

    TOTP_ISSUER: str = Field(default="T-Gaming Trading")
    TOTP_DIGITS: int = Field(default=6)
    TOTP_PERIOD: int = Field(default=30)

    RATE_LIMIT_REQUESTS: int = Field(default=100)
    RATE_LIMIT_WINDOW_SECONDS: int = Field(default=60)
    RATE_LIMIT_LOGIN_REQUESTS: int = Field(default=5)
    RATE_LIMIT_LOGIN_WINDOW_SECONDS: int = Field(default=300)

    CORS_ORIGINS: List[str] = Field(default=["http://localhost:3000", "http://localhost:5173"])
    CORS_ALLOW_CREDENTIALS: bool = Field(default=True)
    CORS_ALLOW_METHODS: List[str] = Field(default=["*"])
    CORS_ALLOW_HEADERS: List[str] = Field(default=["*"])

    AI_SERVICE_URL: str = Field(default="http://localhost:8001")
    AI_SERVICE_TIMEOUT: int = Field(default=30)
    AI_MODEL_VERSION: str = Field(default="v1.0.0")

    MARKET_DATA_PROVIDER: str = Field(default="simulated")
    MARKET_DATA_WEBSOCKET_URL: Optional[str] = Field(default=None)
    MARKET_DATA_API_KEY: Optional[str] = Field(default=None)
    MARKET_DATA_SYMBOLS: List[str] = Field(default=["BTCUSDT", "ETHUSDT", "EURUSD", "GBPUSD", "USDJPY", "AAPL", "GOOGL", "MSFT"])
    PRICE_CACHE_TTL_SECONDS: int = Field(default=1)
    ORDERBOOK_CACHE_TTL_SECONDS: int = Field(default=1)

    MATCHING_ENGINE_TYPE: str = Field(default="price_time")
    MAX_ORDER_QUANTITY: int = Field(default=1_000_000)
    MIN_ORDER_QUANTITY: int = Field(default=1)
    MAX_OPEN_ORDERS_PER_USER: int = Field(default=100)
    ORDER_EXPIRY_DEFAULT_HOURS: int = Field(default=24)
    MAKER_FEE_BPS: int = Field(default=10)
    TAKER_FEE_BPS: int = Field(default=20)

    MAX_POSITION_PER_SYMBOL: int = Field(default=10_000)
    MAX_DAILY_LOSS_PERCENT: float = Field(default=5.0)
    MAX_LEVERAGE: int = Field(default=10)
    MARGIN_CALL_PERCENT: float = Field(default=80.0)
    LIQUIDATION_PERCENT: float = Field(default=90.0)
    POSITION_CHECK_INTERVAL_SECONDS: int = Field(default=10)

    PROMETHEUS_METRICS_ENABLED: bool = Field(default=True)
    PROMETHEUS_METRICS_PATH: str = Field(default="/metrics")
    JAEGER_ENDPOINT: str = Field(default="http://localhost:4317")
    OTLP_EXPORTER_ENDPOINT: str = Field(default="http://localhost:4317")
    LOG_FORMAT: str = Field(default="json")
    STRUCTLOG_PROCESSORS: List[str] = Field(default=[])

    SENTRY_DSN: Optional[str] = Field(default=None)
    SLACK_WEBHOOK_URL: Optional[str] = Field(default=None)
    DISCORD_WEBHOOK_URL: Optional[str] = Field(default=None)
    OPENAI_API_KEY: Optional[str] = Field(default=None)

    azure: AzureSettings = Field(default_factory=AzureSettings)

    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str) -> str:
        if not v:
            import secrets
            return secrets.token_urlsafe(32)
        if len(v) < 32 and os.getenv("ENVIRONMENT") == "production":
            raise ValueError("SECRET_KEY must be at least 32 characters in production")
        return v

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | List[str]) -> List[str]:
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @field_validator("MARKET_DATA_SYMBOLS", mode="before")
    @classmethod
    def parse_symbols(cls, v: str | List[str]) -> List[str]:
        if isinstance(v, str):
            return [s.strip().upper() for s in v.split(",")]
        return [s.upper() for s in v]

    async def load_secrets_from_keyvault(self) -> None:
        """Load secrets from Azure Key Vault if configured."""
        if not self.azure.KEY_VAULT_URL:
            return

        try:
            from azure.identity import DefaultAzureCredential
            from azure.keyvault.secrets import SecretClient

            credential = DefaultAzureCredential()
            client = SecretClient(vault_url=self.azure.KEY_VAULT_URL, credential=credential)

            secret_mapping = {
                "database-url": "DATABASE_URL",
                "redis-url": "REDIS_URL",
                "eventhubs-connection-string": "EVENT_HUBS_CONNECTION_STRING",
                "jwt-secret": "SECRET_KEY",
                "openai-api-key": "OPENAI_API_KEY",
                "sentry-dsn": "SENTRY_DSN",
            }

            for secret_name, attr_name in secret_mapping.items():
                try:
                    secret = client.get_secret(secret_name)
                    setattr(self, attr_name, secret.value)
                except Exception as e:
                    print(f"Warning: Could not load secret {secret_name}: {e}")

        except Exception as e:
            print(f"Warning: Failed to load secrets from Key Vault: {e}")


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
