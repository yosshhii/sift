"""Expose routers for handling Telegram updates."""

from .command_handlers import command_router as command_router
from .document_handlers import document_router as document_router
from .history_handlers import history_router as history_router
