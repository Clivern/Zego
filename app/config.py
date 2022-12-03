# Copyright 2026 Clivern. All rights reserved.
# Use of this source code is governed by the Apache License 2.0
# license that can be found in the LICENSE file.

"""Settings read from the environment and .env, cached for the process."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

from app.const import BASE_DIR


class Envs(BaseSettings):
    """App settings, read from environment variables and .env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Zego"
    app_url: str = "http://localhost:8000"
    log_level: str = "INFO"
    # An async SQLAlchemy URL: sqlite+aiosqlite:/// or postgresql+psycopg://.
    database_url: str = f"sqlite+aiosqlite:///{BASE_DIR / 'storage' / 'db' / 'zego.sqlite3'}"
    # The folder with the built frontend. Without index.html the app serves the API only.
    web_dist_path: Path = BASE_DIR / "web" / "dist"


@lru_cache
def get_envs() -> Envs:
    """Return the app settings, loaded once and cached.

    Returns:
        The app settings.
    """
    return Envs()
