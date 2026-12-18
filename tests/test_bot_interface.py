"""Check Telegram formatting and the actions available from each screen."""

from html import unescape
from xml.etree import ElementTree

import pytest

from sift.bot import lexicon
from sift.bot.callbacks import HelpCallback, HistoryCallback, MenuCallback
from sift.bot.keyboards import (
    build_delete_confirmation_keyboard,
    build_document_keyboard,
    build_history_keyboard,
    build_welcome_keyboard,
)
from sift.database import Document


def test_welcome_navigation() -> None:
    """Keep the welcome and help buttons compatible with the callback filters."""
    history, help_button = build_welcome_keyboard().inline_keyboard
    assert HistoryCallback.unpack(history[0].callback_data).page == 1
    HelpCallback.unpack(help_button[0].callback_data)
    documents, menu = build_welcome_keyboard(show_help=False).inline_keyboard
    assert documents == history
    MenuCallback.unpack(menu[0].callback_data)


@pytest.mark.parametrize("show_obsidian", [True, False])
def test_document_actions(show_obsidian: bool) -> None:
    """Link exports to the document and preserve the original history page."""
    rows = build_document_keyboard(
        document_id=12, page=3, show_obsidian=show_obsidian
    ).inline_keyboard
    exports = ["export_md:12"]
    if show_obsidian:
        exports.append("export_obsidian:12")
    assert [row[0].callback_data for row in rows[:-2]] == exports
    assert [button.callback_data for button in rows[-2]] == ["history:3", "delete:12:3"]
    assert rows[-1][0].callback_data == MenuCallback().pack()


def test_menu_and_history_navigation() -> None:
    """Keep the menu below pagination, including when history is empty."""
    doc = Document(id=12, file_name="test.txt")
    rows = build_history_keyboard([doc], page=2, has_next=True).inline_keyboard
    assert [(b.text, b.callback_data) for b in rows[-2]] == [
        (lexicon.PREVIOUS, "history:1"),
        (lexicon.NEXT, "history:3"),
    ]
    empty = build_history_keyboard([], page=1, has_next=False).inline_keyboard
    confirm = build_delete_confirmation_keyboard(document_id=12, page=2).inline_keyboard
    assert empty == [rows[-1]] == [confirm[-1]]
    assert empty[0][0].callback_data == MenuCallback().pack()


def test_summary_escapes_user_and_model_text() -> None:
    """Render filenames and model output literally, including HTML-like text."""
    name = "R&D <test>.md"
    text = "• a < b & b > c\n• <b>literal</b>"
    root = ElementTree.fromstring(f"<root>{lexicon.summary(name, text)}</root>")
    assert root.findtext("b") == name
    assert "".join(root.itertext()).endswith(text)
    assert len(root.findall("b")) == 1


def test_long_summary_preview() -> None:
    """Keep text that fits and label a shortened Markdown preview."""
    text = "&" * 4096
    assert unescape(lexicon.summary("test.txt", text)) == text
    preview = lexicon.summary("a" * 120, text + "x")
    root = ElementTree.fromstring(f"<root>{preview}</root>")
    assert len("".join(root.itertext())) <= 4096
    assert "Markdown" in preview
