"""Application settings and configuration management."""
from functools import lru_cache
from pathlib import Path
from typing import List, Optional

from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic_extra_types.payment import PaymentCardNumber


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application
    APP_NAME: str = "KYRO ID MARKET"
    APP_ENV: str = "production"
    DEBUG: bool = False
    SECRET_KEY: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    # Telegram Bot
    BOT_TOKEN: str
    BOT_USERNAME: str
    WEBHOOK_URL: str
    WEBHOOK_PATH: str = "/webhook"
    WEBHOOK_SECRET: str

    # Database
    DATABASE_URL: str
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_POOL_TIMEOUT: int = 30

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: Optional[str] = None
    REDIS_DB: int = 0

    # Admin Dashboard
    ADMIN_HOST: str = "0.0.0.0"
    ADMIN_PORT: int = 8000
    ADMIN_WORKERS: int = 4

    # Payment Gateway - Razorpay
    RAZORPAY_KEY_ID: str
    RAZORPAY_KEY_SECRET: str
    RAZORPAY_WEBHOOK_SECRET: str
    RAZORPAY_TEST_MODE: bool = True

    # Payment Gateway - Cashfree (Alternative)
    CASHFREE_APP_ID: Optional[str] = None
    CASHFREE_SECRET_KEY: Optional[str] = None
    CASHFREE_WEBHOOK_SECRET: Optional[str] = None
    CASHFREE_TEST_MODE: bool = True

    # Commission Settings
    DEFAULT_COMMISSION_PERCENT: float = 5.0
    MIN_COMMISSION_PERCENT: float = 1.0
    MAX_COMMISSION_PERCENT: float = 15.0

    # Wallet Settings
    MIN_WITHDRAWAL_AMOUNT: float = 100.0
    MAX_WITHDRAWAL_AMOUNT: float = 100000.0
    WITHDRAWAL_PROCESSING_DAYS: int = 3
    AUTO_APPROVE_WITHDRAWAL_BELOW: float = 5000.0

    # Notification Settings
    TELEGRAM_NOTIFICATION_CHAT_ID: Optional[str] = None
    ENABLE_EMAIL_NOTIFICATIONS: bool = False
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: str = "noreply@kyro.id"

    # File Storage
    UPLOAD_DIR: str = "/app/uploads"
    MAX_FILE_SIZE_MB: int = 10
    ALLOWED_EXTENSIONS: str = "jpg,jpeg,png,webp"

    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 30
    RATE_LIMIT_WINDOW: int = 60

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    LOG_FILE: str = "/app/logs/kyro-market.log"

    # Backup
    BACKUP_ENABLED: bool = True
    BACKUP_SCHEDULE: str = "0 2 * * *"
    BACKUP_RETENTION_DAYS: int = 30
    BACKUP_S3_BUCKET: Optional[str] = None
    BACKUP_S3_ACCESS_KEY: Optional[str] = None
    BACKUP_S3_SECRET_KEY: Optional[str] = None

    # Security
    CORS_ORIGINS: str = "https://your-domain.com,https://admin.your-domain.com"
    TRUSTED_HOSTS: str = "your-domain.com,admin.your-domain.com"
    BCRYPT_ROUNDS: int = 12

    @field_validator("ALLOWED_EXTENSIONS")
    @classmethod
    def parse_allowed_extensions(cls, v: str) -> List[str]:
        return [ext.strip().lower() for ext in v.split(",")]

    @field_validator("CORS_ORIGINS", "TRUSTED_HOSTS")
    @classmethod
    def parse_comma_separated(cls, v: str) -> List[str]:
        return [host.strip() for host in v.split(",")]

    @field_validator("SECRET_KEY", "JWT_SECRET_KEY")
    @classmethod
    def validate_secret_length(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("Secret key must be at least 32 characters")
        return v

    @field_validator("DATABASE_URL")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        if not v.startswith(("postgresql://", "postgresql+asyncpg://")):
            raise ValueError("DATABASE_URL must be a PostgreSQL connection string")
        return v

    @model_validator(mode="after")
    def validate_payment_config(self) -> "Settings":
        """Ensure at least one payment gateway is configured."""
        has_razorpay = bool(self.RAZORPAY_KEY_ID and self.RAZORPAY_KEY_SECRET)
        has_cashfree = bool(self.CASHFREE_APP_ID and self.CASHFREE_SECRET_KEY)
        if not has_razorpay and not has_cashfree:
            raise ValueError("At least one payment gateway must be configured")
        return self

    @property
    def cors_origins_list(self) -> List[str]:
        return self.CORS_ORIGINS

    @property
    def trusted_hosts_list(self) -> List[str]:
        return self.TRUSTED_HOSTS

    @property
    def allowed_extensions_list(self) -> List[str]:
        return self.ALLOWED_EXTENSIONS


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()