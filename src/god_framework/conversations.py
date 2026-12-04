"""Explicit, bounded import of user-provided JSONL conversation exports."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

MAX_IMPORT_BYTES = 5 * 1024 * 1024
MAX_RECORDS = 10_000
MAX_MESSAGES_PER_CONVERSATION = 2_000
ALLOWED_ROLES = {"system", "developer", "user", "assistant", "tool"}


class ConversationImportError(ValueError):
    """Raised when a conversation export violates the import contract."""


def import_jsonl(
    path: str | Path,
    *,
    include_ids: set[str] | None = None,
    exclude_ids: set[str] | None = None,
    consent: bool = False,
) -> list[dict[str, Any]]:
    """Import selected JSONL records after explicit consent.

    Imported message text is always labelled untrusted. This function does not
    execute prompts, connect to provider accounts, or infer consent.
    """
    if not consent:
        raise ConversationImportError("Explicit user consent is required.")
    source = Path(path)
    try:
        if source.stat().st_size > MAX_IMPORT_BYTES:
            raise ConversationImportError("Import exceeds the 5 MiB size limit.")
        raw = source.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ConversationImportError(f"Unable to read import: {exc}") from exc

    records: list[dict[str, Any]] = []
    for line_number, line in enumerate(raw.splitlines(), start=1):
        if not line.strip():
            continue
        if len(records) >= MAX_RECORDS:
            raise ConversationImportError("Import exceeds the record limit.")
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ConversationImportError(f"Invalid JSON on line {line_number}.") from exc
        if not isinstance(item, dict):
            raise ConversationImportError(f"Line {line_number} must be a JSON object.")
        conversation_id = item.get("id")
        messages = item.get("messages")
        if not isinstance(conversation_id, str) or not conversation_id:
            raise ConversationImportError(f"Line {line_number} has no valid id.")
        if include_ids is not None and conversation_id not in include_ids:
            continue
        if exclude_ids and conversation_id in exclude_ids:
            continue
        if not isinstance(messages, list) or len(messages) > MAX_MESSAGES_PER_CONVERSATION:
            raise ConversationImportError(f"Line {line_number} has invalid messages.")
        normalized = []
        for message in messages:
            if not isinstance(message, dict) or message.get("role") not in ALLOWED_ROLES:
                raise ConversationImportError(f"Line {line_number} has an invalid message role.")
            content = message.get("content")
            if not isinstance(content, str):
                raise ConversationImportError(f"Line {line_number} has non-text content.")
            normalized.append({"role": message["role"], "content": content, "trust": "untrusted"})
        records.append({
            "id": conversation_id,
            "messages": normalized,
            "source": str(item.get("source", "user-provided")),
            "trust": "untrusted",
        })
    return records
