"""Load application settings from environment variables."""

from dataclasses import dataclass
from pathlib import Path

from environs import Env


@dataclass
class Bot:
    """Store the Telegram bot token."""

    token: str


@dataclass
class LLM:
    """Store the Groq LLM token and model settings."""

    token: str
    model: str


@dataclass
class Database:
    """Store PostgreSQL connection settings."""

    host: str
    port: int
    name: str
    user: str
    password: str


@dataclass
class Obsidian:
    """Store optional local Obsidian integration settings."""

    enabled: bool
    vault_path: Path | None
    owner_id: int | None

    def can_export(self, telegram_id: int) -> bool:
        """Check whether the user can export notes to Obsidian."""
        return (
            self.enabled
            and self.vault_path is not None
            and self.owner_id == telegram_id
        )


@dataclass
class Config:
    """Group application settings."""

    bot: Bot
    llm: LLM
    db: Database
    obsidian: Obsidian


def load_database_config(env: Env | None = None) -> Database:
    """Load PostgreSQL connection settings."""
    if env is None:
        env = Env()
        env.read_env()

    return Database(
        host=env("POSTGRES_HOST"),
        port=env.int("POSTGRES_PORT"),
        name=env("POSTGRES_DB"),
        user=env("POSTGRES_USER"),
        password=env("POSTGRES_PASSWORD"),
    )


def load_obsidian_config(env: Env | None = None) -> Obsidian:
    """Load optional Obsidian integration settings."""
    if env is None:
        env = Env()
        env.read_env()

    enabled = env.str("OBSIDIAN_ENABLED", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    if not enabled:
        return Obsidian(enabled=False, vault_path=None, owner_id=None)

    vault_raw = env.str("OBSIDIAN_VAULT_PATH", "").strip()
    owner_raw = env.str("OBSIDIAN_OWNER_ID", "").strip()
    if not vault_raw:
        raise ValueError("OBSIDIAN_VAULT_PATH is required when Obsidian is enabled.")
    if not owner_raw:
        raise ValueError("OBSIDIAN_OWNER_ID is required when Obsidian is enabled.")

    return Obsidian(
        enabled=True,
        vault_path=Path(vault_raw).expanduser(),
        owner_id=env.int("OBSIDIAN_OWNER_ID"),
    )


def load_config(path: str | None = None) -> Config:
    """Read environment variables and build application configuration."""
    env = Env()
    env.read_env(path)

    return Config(
        bot=Bot(token=env("BOT_TOKEN")),
        llm=LLM(token=env("GROQ_API_TOKEN"), model=env("GROQ_MODEL")),
        db=load_database_config(env),
        obsidian=load_obsidian_config(env),
    )
