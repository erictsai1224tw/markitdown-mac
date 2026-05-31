import io
import os

from markitdown import MarkItDown, StreamInfo


def convert_bytes(filename: str, data: bytes) -> dict:
    """Convert raw file bytes to Markdown.

    Returns {"filename", "markdown", "error"}: on success markdown is the text
    and error is None; on failure markdown is None and error is the message.
    Each call is isolated so one bad file never breaks a batch.
    """
    name = filename or "file"
    extension = os.path.splitext(name)[1] or None
    try:
        stream_info = StreamInfo(filename=name, extension=extension)
        result = MarkItDown().convert_stream(io.BytesIO(data), stream_info=stream_info)
        return {"filename": name, "markdown": result.markdown, "error": None}
    except Exception as exc:  # per-file isolation
        return {"filename": name, "markdown": None, "error": str(exc)}
