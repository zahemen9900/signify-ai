from __future__ import annotations

import json
from collections.abc import AsyncIterator, Iterable, Iterator, Mapping
from typing import Any

from ._errors import StreamError


def iter_ndjson(chunks: Iterable[bytes]) -> Iterator[Mapping[str, Any]]:
    buffer = b""
    for chunk in chunks:
        buffer += chunk
        while b"\n" in buffer:
            line, buffer = buffer.split(b"\n", 1)
            if line.strip():
                yield _decode_line(line)
    if buffer.strip():
        raise StreamError(
            "The NDJSON stream ended with a truncated record", code="truncated_stream"
        )


async def aiter_ndjson(chunks: AsyncIterator[bytes]) -> AsyncIterator[Mapping[str, Any]]:
    buffer = b""
    async for chunk in chunks:
        buffer += chunk
        while b"\n" in buffer:
            line, buffer = buffer.split(b"\n", 1)
            if line.strip():
                yield _decode_line(line)
    if buffer.strip():
        raise StreamError(
            "The NDJSON stream ended with a truncated record", code="truncated_stream"
        )


def _decode_line(line: bytes) -> Mapping[str, Any]:
    try:
        value = json.loads(line)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise StreamError("The API returned malformed NDJSON", code="malformed_stream") from exc
    if not isinstance(value, Mapping):
        raise StreamError("The API returned a non-object stream record", code="malformed_stream")
    return value
