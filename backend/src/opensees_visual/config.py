"""Configuración por variables de entorno (prefijo OSV_) o archivo backend/.env."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="OSV_", env_file=BACKEND_ROOT / ".env", extra="ignore")

    opensees_dir: Path | None = Path.home() / "opensees-install" / "bin"
    records_dir: Path = BACKEND_ROOT / "data" / "records"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
