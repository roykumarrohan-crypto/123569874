"""Configuration management for Project Nova (Cosmic ki baddie V2)."""

from __future__ import annotations

from dataclasses import dataclass, field
import os
from pathlib import Path
from typing import Optional, Set

BASE_DIR = Path(__file__).resolve().parents[2]

try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR / ".env")
except Exception:
    pass


def _parse_bool(value: str, default: bool = True) -> bool:
    clean = value.strip().lower()
    if not clean:
        return default
    return clean in ("1", "true", "yes", "on")


@dataclass
class BotConfig:
    """Strongly-typed runtime configuration loaded from environment variables."""

    discord_token: str = ""
    default_prefix: str = "!"
    database_path: Path = Path("data/nova.db")
    owner_ids: Set[int] = field(default_factory=set)
    sync_commands_on_startup: bool = True
    dev_guild_id: Optional[int] = None
    log_level: str = "INFO"
    ffmpeg_executable: str = "ffmpeg"
    health_port: Optional[int] = None

    @classmethod
    def from_env(cls) -> "BotConfig":
        raw_owners = os.getenv("BOT_OWNER_IDS", "").strip()
        owners: Set[int] = set()
        for part in raw_owners.split(","):
            clean = part.strip()
            if clean.isdigit():
                owners.add(int(clean))

        raw_guild = os.getenv("DEV_GUILD_ID", "").strip()
        dev_guild = int(raw_guild) if raw_guild.isdigit() else None

        # Bot-Hosting.net injects SERVER_PORT; fall back to PORT or HEALTH_PORT
        enable_health = _parse_bool(os.getenv("ENABLE_HEALTH_SERVER", "true"), default=True)
        raw_port = (
            os.getenv("SERVER_PORT", "").strip()
            or os.getenv("PORT", "").strip()
            or os.getenv("HEALTH_PORT", "").strip()
        )
        health_port = int(raw_port) if (enable_health and raw_port.isdigit()) else None

        db_path_str = os.getenv("DATABASE_PATH", "data/nova.db").strip() or "data/nova.db"
        db_path = Path(db_path_str)
        if not db_path.is_absolute():
            db_path = BASE_DIR / db_path

        sync_flag = _parse_bool(os.getenv("SYNC_COMMANDS_ON_STARTUP", "true"), default=True)
        token = os.getenv("DISCORD_TOKEN", "").strip() or os.getenv("TOKEN", "").strip()

        return cls(
            discord_token=token,
            default_prefix=os.getenv("DEFAULT_PREFIX", "!").strip() or "!",
            database_path=db_path,
            owner_ids=owners,
            sync_commands_on_startup=sync_flag,
            dev_guild_id=dev_guild,
            log_level=os.getenv("LOG_LEVEL", "INFO").strip().upper(),
            ffmpeg_executable=os.getenv("FFMPEG_PATH", "ffmpeg").strip() or "ffmpeg",
            health_port=health_port,
        )
