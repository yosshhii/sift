"""Load Telegram bot settings from environment variables."""

from dataclasses import dataclass

from environs import Env


@dataclass
class Bot:
    """Store the Telegram bot token."""

    token: str


@dataclass
class Config:
    """Group settings for the sift bot."""

    bot: Bot


def load_config(path: str | None = None) -> Config:
    """Read the environment and build the bot configuration."""
    env = Env()
    env.read_env(path)

    return Config(bot=Bot(token=env("BOT_TOKEN")))
