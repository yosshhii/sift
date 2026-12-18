"""Define callback data structures for inline keyboards."""

from aiogram.filters.callback_data import CallbackData


class HistoryCallback(CallbackData, prefix="history"):
    """Represent a document history page."""

    page: int


class DocumentCallback(CallbackData, prefix="document"):
    """Identify a saved document and its history page."""

    document_id: int
    page: int


class DeleteCallback(DocumentCallback, prefix="delete"):
    """Request confirmation before deleting a document."""


class ConfirmDeleteCallback(DocumentCallback, prefix="confirm_delete"):
    """Confirm deletion of a saved document."""


class MarkdownExportCallback(CallbackData, prefix="export_md"):
    """Download a saved summary as Markdown."""

    document_id: int


class ObsidianExportCallback(CallbackData, prefix="export_obsidian"):
    """Save a summary in the owner's local vault."""

    document_id: int


class HelpCallback(CallbackData, prefix="help"):
    """Open instructions from the welcome message."""


class MenuCallback(CallbackData, prefix="menu"):
    """Return to the welcome screen."""
