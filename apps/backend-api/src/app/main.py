"""Main FastAPI application entrypoint with Azure integration."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_fastapi_instrumentator import Instrumentator
import structlog

from app.config import settings
from app.api.v1 import auth, market, order, user
from app.middleware.prometheus import PrometheusMiddleware
from app.middleware.tracing import TracingMiddleware
from app.utils.logger import setup_logging
from app.db.session import init_db, close_db
from app.services.market_service import MarketService
from app.services.order_service import OrderService


# Setup structured logging
setup_logging()
logger = structlog.get_logger()


# Global service instances
market_service: MarketService | None = None
order_service: OrderService | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager with Azure services initialization."""
    global market_service, order_service
    
    logger.info("starting_application", environment=settings.ENVIRONMENT)
    
    # Load secrets from Azure Key Vault
    await settings.load_secrets_from_keyvault()
    
    # Initialize database
    await init_db()
    logger.info("database_initialized")
    
    # Initialize services
    market_service = MarketService()
    await market_service.start()
    logger.info("market_service_started")
    
    order_service = OrderService()
    await order_service.start()
    logger.info("order_service_started")
    
    yield
    
    # Shutdown
    logger.info("shutting_down_application")
    
    if market_service:
        await market_service.stop()
    if order_service:
        await order_service.stop()
    
    await close_db()
    logger.info("application_shutdown_complete")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="T-Gaming Trading Platform API - Forex, Crypto, Stocks Trading",
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
    openapi_url="/openapi.json" if settings.ENVIRONMENT != "production" else None,
    lifespan=lifespan,
)

# =========================================================================
# MIDDLEWARE
# =========================================================================

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

# Prometheus Metrics
if settings.PROMETHEUS_METRICS_ENABLED:
    Instrumentator(
        should_group_status_codes=False,
        should_ignore_untemplated=True,
        should_respect_env_var=True,
        should_instrument_requests_inprogress=True,
        excluded_handlers=[".*health.*", ".*metrics.*"],
    ).instrument(app).expose(app, endpoint=settings.PROMETHEUS_METRICS_PATH)

# Custom Prometheus Middleware (for business metrics)
app.add_middleware(PrometheusMiddleware)

# Distributed Tracing
app.add_middleware(TracingMiddleware)


# =========================================================================
# EXCEPTION HANDLERS
# =========================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler with structured logging."""
    logger.exception(
        "unhandled_exception",
        path=request.url.path,
        method=request.method,
        error=str(exc),
        error_type=type(exc).__name__,
    )
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "request_id": request.headers.get("X-Request-ID", "unknown"),
        },
    )


# =========================================================================
# HEALTH CHECK
# =========================================================================

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for load balancers."""
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
    }


@app.get("/ready", tags=["Health"])
async def readiness_check():
    """Readiness check - verifies dependencies."""
    checks = {
        "database": "unknown",
        "redis": "unknown",
        "kafka": "unknown",
    }
    
    # Check database
    try:
        from app.db.session import async_session_maker
        from sqlalchemy import text
        async with async_session_maker() as session:
            await session.execute(text("SELECT 1"))
        checks["database"] = "healthy"
    except Exception as e:
        checks["database"] = f"unhealthy: {e}"
    
    # Check Redis
    try:
        import redis.asyncio as redis
        r = redis.from_url(settings.REDIS_URL)
        await r.ping()
        await r.close()
        checks["redis"] = "healthy"
    except Exception as e:
        checks["redis"] = f"unhealthy: {e}"
    
    # Check Kafka/Event Hubs
    try:
        from aiokafka import AIOKafkaProducer
        producer = AIOKafkaProducer(bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS)
        await producer.start()
        await producer.stop()
        checks["kafka"] = "healthy"
    except Exception as e:
        checks["kafka"] = f"unhealthy: {e}"
    
    all_healthy = all(v == "healthy" for v in checks.values())
    
    return JSONResponse(
        status_code=200 if all_healthy else 503,
        content={
            "status": "ready" if all_healthy else "not_ready",
            "checks": checks,
        },
    )


# =========================================================================
# ROUTERS
# =========================================================================

app.include_router(auth.router, prefix=f"{settings.API_V1_PREFIX}/auth", tags=["Authentication"])
app.include_router(user.router, prefix=f"{settings.API_V1_PREFIX}/user", tags=["User"])
app.include_router(market.router, prefix=f"{settings.API_V1_PREFIX}/market", tags=["Market Data"])
app.include_router(order.router, prefix=f"{settings.API_V1_PREFIX}/order", tags=["Orders"])


# =========================================================================
# ROOT ENDPOINT
# =========================================================================

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "T-Gaming Trading Platform API",
        "docs": "/docs",
        "health": "/health",
        "ready": "/ready",
        "metrics": settings.PROMETHEUS_METRICS_PATH,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        workers=settings.WORKERS if settings.ENVIRONMENT == "production" else 1,
        reload=settings.ENVIRONMENT == "development",
        log_level=settings.LOG_LEVEL.lower(),
    )
