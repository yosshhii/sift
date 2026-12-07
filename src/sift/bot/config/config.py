"""Load Telegram bot settings from environment variables."""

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
class Config:
    """Group settings for the sift bot."""

    bot: Bot
    llm: LLM


def load_config(path: str | None = None) -> Config:
    """Read the environment and build the bot configuration."""
    env = Env()
    env.read_env(path)

    return Config(
        bot=Bot(token=env("BOT_TOKEN")),
        llm=LLM(token=env("GROQ_API_TOKEN"), model=env("GROQ_MODEL")),
    )
