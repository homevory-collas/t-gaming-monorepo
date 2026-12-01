"""Test suite for app.config module."""

import pytest
from unittest.mock import patch, MagicMock
from pydantic import ValidationError
from app.config import Settings, AzureSettings


@pytest.fixture
async def mock_settings():
    """Fixture for mocking settings."""
    with patch("app.config.settings", new_callable=MagicMock) as mock_settings:
        mock_settings.DATABASE_URL = "postgresql+asyncpg://user:pass@localhost:5432/testdb"
        mock_settings.REDIS_URL = "redis://localhost:6379/0"
        mock_settings.KAFKA_BOOTSTRAP_SERVERS = "localhost:9092"
        mock_settings.ENVIRONMENT = "test"
        yield mock_settings


class TestSettings:
    """Test cases for Settings class."""

    def test_settings_initialization(self):
        """Test if settings are initialized correctly."""
        settings = Settings()
        assert settings.ENVIRONMENT == "development"
        assert settings.APP_NAME == "T-Gaming Trading API"
        assert settings.DATABASE_URL == "postgresql+asyncpg://user:pass@localhost:5432/tgaming"
        assert settings.REDIS_URL == "redis://localhost:6379/0"
        assert settings.KAFKA_BOOTSTRAP_SERVERS == "localhost:9092"

    def test_settings_validation(self):
        """Test if settings validation works correctly."""
        with pytest.raises(ValidationError):
            Settings(DATABASE_URL="invalid-url")

    def test_azure_settings_initialization(self):
        """Test if Azure settings are initialized correctly."""
        azure_settings = AzureSettings(
            KEY_VAULT_URL="https://test-vault.vault.azure.net",
            KEY_VAULT_TENANT_ID="test-tenant",
            STORAGE_ACCOUNT_NAME="test-storage",
            EVENT_HUBS_NAMESPACE="test-eventhubs",
            COSMOS_ENDPOINT="https://test-cosmos.documents.azure.com:443/",
        )
        assert azure_settings.KEY_VAULT_URL == "https://test-vault.vault.azure.net"
        assert azure_settings.KEY_VAULT_TENANT_ID == "test-tenant"
        assert azure_settings.STORAGE_ACCOUNT_NAME == "test-storage"
        assert azure_settings.EVENT_HUBS_NAMESPACE == "test-eventhubs"
        assert azure_settings.COSMOS_ENDPOINT == "https://test-cosmos.documents.azure.com:443/"

    @patch("app.config.settings.load_secrets_from_keyvault")
    async def test_load_secrets_from_keyvault(self, mock_load_secrets):
        """Test loading secrets from Azure Key Vault."""
        settings = Settings()
        settings.azure.KEY_VAULT_URL = "https://test-vault.vault.azure.net"
        
        # Mock the secret client
        mock_client = MagicMock()
        mock_secret = MagicMock()
        mock_secret.value = "test-secret-value"
        mock_client.get_secret.return_value = mock_secret
        
        with patch("app.config.SecretClient", return_value=mock_client):
            await settings.load_secrets_from_keyvault()

        mock_load_secrets.assert_called_once()
        assert settings.DATABASE_URL == "test-secret-value"

    def test_secret_key_generation(self):
        """Test if secret key is generated correctly."""
        with patch("app.config.secrets.token_urlsafe", return_value="test-secret-key"):
            settings = Settings(SECRET_KEY="")
            assert settings.SECRET_KEY == "test-secret-key"

    def test_cors_origins_parsing(self):
        """Test if CORS origins are parsed correctly."""
        settings = Settings(CORS_ORIGINS="http://localhost:3000,http://localhost:5173")
        assert settings.CORS_ORIGINS == ["http://localhost:3000", "http://localhost:5173"]

    def test_market_data_symbols_parsing(self):
        """Test if market data symbols are parsed correctly."""
        settings = Settings(MARKET_DATA_SYMBOLS="BTCUSDT,ETHUSDT")
        assert settings.MARKET_DATA_SYMBOLS == ["BTCUSDT", "ETHUSDT"]

    def test_settings_cache(self):
        """Test if settings are cached correctly."""
        from app.config import get_settings
        
        settings1 = get_settings()
        settings2 = get_settings()
        
        assert settings1 is settings2


class TestSettingsIntegration:
    """Integration tests for Settings class."""

    @pytest.mark.asyncio
    async def test_settings_integration(self):
        """Test settings integration with Azure services."""
        settings = Settings(
            ENVIRONMENT="test",
            DATABASE_URL="postgresql+asyncpg://user:pass@localhost:5432/testdb",
            REDIS_URL="redis://localhost:6379/0",
            KAFKA_BOOTSTRAP_SERVERS="localhost:9092",
            azure=AzureSettings(
                KEY_VAULT_URL="https://test-vault.vault.azure.net",
                KEY_VAULT_TENANT_ID="test-tenant",
            )
        )
        
        # Test database connection
        try:
            from sqlalchemy.ext.asyncio import create_async_engine
            engine = create_async_engine(settings.DATABASE_URL)
            async with engine.begin() as conn:
                await conn.run_sync(lambda sync_conn: sync_conn.execute("SELECT 1"))
            assert True
        except Exception as e:
            pytest.fail(f"Database connection failed: {e}")

        # Test Redis connection
        try:
            import redis.asyncio as redis
            r = redis.from_url(settings.REDIS_URL)
            await r.ping()
            await r.close()
            assert True
        except Exception as e:
            pytest.fail(f"Redis connection failed: {e}")

        # Test Kafka connection
        try:
            from aiokafka import AIOKafkaConsumer
            consumer = AIOKafkaConsumer(
                "test-topic",
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                group_id="test-group"
            )
            await consumer.start()
            await consumer.stop()
            assert True
        except Exception as e:
            pytest.fail(f"Kafka connection failed: {e}")

        # Test Azure Key Vault connection
        if settings.azure.KEY_VAULT_URL:
            try:
                from azure.identity import DefaultAzureCredential
                from azure.keyvault.secrets import SecretClient
                credential = DefaultAzureCredential()
                client = SecretClient(
                    vault_url=settings.azure.KEY_VAULT_URL,
                    credential=credential
                )
                # Try to get a secret (this might fail if the vault doesn't exist)
                secret = client.get_secret("test-secret")
                assert True
            except Exception as e:
                pytest.warns(f"Azure Key Vault connection test failed: {e}")


if __name__ == "__main__":
    pytest.main(["-v", "-s", "test_config.py"])
