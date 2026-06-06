from __future__ import annotations


def escape_text(value: object) -> str:
    """Escape an RFC5545 TEXT value.

    RFC5545 text values escape backslash, comma, semicolon and line breaks.
    """
    text = str(value)
    return (
        text.replace("\\", "\\\\")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\n", "\\n")
        .replace(";", "\\;")
        .replace(",", "\\,")
    )


def escape_param_value(value: object) -> str:
    """Escape an RFC5545 parameter value using RFC6868 caret encoding."""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    return text.replace("^", "^^").replace("\n", "^n").replace('"', "^'")


def format_param_value(value: object) -> str:
    text = escape_param_value(value)
    if any(ch in text for ch in ':;,') or text != str(value):
        return f'"{text}"'
    return text


def fold_ical_line(line: str) -> str:
    """Fold one content line at 75 octets without splitting UTF-8 bytes."""
    if len(line.encode("utf-8")) <= 75:
        return line

    chunks: list[str] = []
    current = ""
    limit = 75
    for char in line:
        candidate = current + char
        if current and len(candidate.encode("utf-8")) > limit:
            chunks.append(current)
            current = char
            limit = 74  # continuation lines include the leading space octet
        else:
            current = candidate
    if current:
        chunks.append(current)

    return "\r\n ".join(chunks)


def content_line(name: str, value: object, params: dict[str, object] | None = None, *, escape: bool = True) -> str:
    """Build and fold an RFC5545 content line."""
    param_text = ""
    if params:
        param_text = "".join(f";{key}={format_param_value(val)}" for key, val in params.items())
    rendered_value = escape_text(value) if escape else str(value)
    return fold_ical_line(f"{name}{param_text}:{rendered_value}")
