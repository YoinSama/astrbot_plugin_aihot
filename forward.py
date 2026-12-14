"""Build bounded OneBot v11 forward messages without changing text formatting."""

from __future__ import annotations

MAX_FORWARD_NODE_CHARS = 1_800
MAX_FORWARD_NODE_LINES = 40


def split_forward_text(
    text: str,
    *,
    max_chars: int = MAX_FORWARD_NODE_CHARS,
    max_lines: int = MAX_FORWARD_NODE_LINES,
) -> list[str]:
    """Split an existing rendered message into bounded, ordered forward nodes."""

    if max_chars <= 0 or max_lines <= 0:
        raise ValueError("forward node limits must be positive")
    normalized = str(text).replace("\r\n", "\n").replace("\r", "\n").strip()
    if not normalized:
        return []

    chunks: list[str] = []
    current: list[str] = []
    current_chars = 0

    def flush() -> None:
        nonlocal current, current_chars
        if current:
            chunks.append("\n".join(current))
            current = []
            current_chars = 0

    for original_line in normalized.split("\n"):
        line = original_line
        while len(line) > max_chars:
            flush()
            chunks.append(line[:max_chars])
            line = line[max_chars:]

        added_chars = len(line) + (1 if current else 0)
        if current and (
            len(current) >= max_lines or current_chars + added_chars > max_chars
        ):
            flush()
            added_chars = len(line)
        current.append(line)
        current_chars += added_chars

    flush()
    return chunks


def build_forward_nodes(text: str, *, uin: str, name: str = "AI HOT"):
    """Create a OneBot ``Nodes`` component; imports stay lazy for standalone tests."""

    sender_id = str(uin).strip()
    chunks = split_forward_text(text)
    if not sender_id:
        raise ValueError("OneBot forward sender id is required")
    if not chunks:
        raise ValueError("OneBot forward content is empty")

    from astrbot.api.message_components import Node, Nodes, Plain

    return Nodes(
        [Node(uin=sender_id, name=name, content=[Plain(chunk)]) for chunk in chunks]
    )
