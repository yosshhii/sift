"""Load application settings from environment variables."""

from dataclasses import dataclass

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
class Config:
    """Group application settings."""

    bot: Bot
    llm: LLM
    db: Database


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


def load_config(path: str | None = None) -> Config:
    """Read environment variables and build application configuration."""
    env = Env()
    env.read_env(path)

    return Config(
        bot=Bot(token=env("BOT_TOKEN")),
        llm=LLM(token=env("GROQ_API_TOKEN"), model=env("GROQ_MODEL")),
        db=load_database_config(env),
    )
