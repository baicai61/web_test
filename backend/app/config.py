from pathlib import Path

from pydantic_settings import BaseSettings

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_PROJECT_ROOT = _BACKEND_DIR.parent


class Settings(BaseSettings):
    app_name: str = "考公在线教育平台 API"
    debug: bool = True
    api_prefix: str = "/api/v1"
    admin_prefix: str = "/admin/v1"
    secret_key: str = "dev-secret-key-change-in-production"
    access_token_expire_minutes: int = 60
    database_url: str = f"sqlite:///{_BACKEND_DIR / 'edu_platform.db'}"
    redis_url: str = "redis://localhost:6379/0"
    mock_payment: bool = True
    videos_dir: Path = _PROJECT_ROOT / "data" / "videos"

    class Config:
        env_file = ".env"


settings = Settings()
