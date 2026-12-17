"""Save Markdown notes to a local Obsidian vault."""

import os
from pathlib import Path

from sift.core.export import markdown_filename


def save_to_obsidian(
    markdown: str,
    *,
    file_name: str,
    document_id: int,
    vault_path: Path,
) -> Path:
    """Create a new Markdown note without overwriting existing files.

    Args:
        markdown: Markdown note content.
        file_name: Original uploaded file name.
        document_id: Identifier of the stored document.
        vault_path: Target directory for exported notes.

    Returns:
        Path to the saved note.

    Raises:
        FileExistsError: If the target note already exists.
        OSError: If the directory or note cannot be written.
        ValueError: If the target path escapes the vault directory.
    """
    vault = vault_path.expanduser().resolve()
    if vault.is_file():
        raise NotADirectoryError("The configured vault is a file.")
    vault.mkdir(parents=True, exist_ok=True)
    max_length = 255
    if os.name == "nt":
        # Allow for the parent path and separator on Windows without long paths.
        parent_length = len(str(vault).encode("utf-16-le")) // 2
        max_length = min(max_length, 259 - parent_length - 1)
    target = vault / markdown_filename(
        file_name, document_id=document_id, max_length=max_length
    )
    if target.parent != vault:
        raise ValueError("Refusing to write outside the Obsidian vault.")

    # Exclusive creation also protects edits when two exports run concurrently.
    with target.open("x", encoding="utf-8") as note:
        note.write(markdown)
    return target
