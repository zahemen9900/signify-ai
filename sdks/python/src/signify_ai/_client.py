from __future__ import annotations

import os
import platform
import random
import time
import uuid
from collections.abc import AsyncIterator, Iterator, Mapping, Sequence
from contextlib import AbstractAsyncContextManager, AbstractContextManager
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from types import TracebackType
from typing import Any

import httpx

from ._errors import APIConnectionError, APITimeoutError, ConfigurationError, error_from_response
from ._models import (
    AsyncJob,
    Capabilities,
    MotionChunk,
    SignToTextResult,
    TextToSignResult,
    UsageEstimate,
    UsageEventList,
    UsageSummary,
)
from ._streaming import aiter_ndjson, iter_ndjson
from ._version import __version__

DEFAULT_BASE_URL = "https://api.signify-ai.org"
DEFAULT_API_VERSION = "2026-08-09"


def _resolve_key(api_key: str | None) -> str:
    value = api_key if api_key is not None else os.getenv("SIGNIFY_API_KEY")
    if not value or not value.strip():
        raise ConfigurationError(
            "Set SIGNIFY_API_KEY or pass api_key= when constructing the client",
            code="missing_api_key",
        )
    return value.strip()


def _headers(api_key: str, api_version: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {api_key}",
        "Signify-API-Version": api_version,
        "User-Agent": f"signify-ai-python/{__version__} Python/{platform.python_version()}",
        "Accept": "application/json",
    }


def _retry_delay(response: httpx.Response | None, attempt: int) -> float:
    if response is not None:
        value = response.headers.get("Retry-After")
        if value:
            try:
                return min(10.0, max(0.0, float(value)))
            except ValueError:
                try:
                    retry_at = parsedate_to_datetime(value)
                    if retry_at.tzinfo is None:
                        retry_at = retry_at.replace(tzinfo=timezone.utc)
                    return min(
                        10.0,
                        max(0.0, (retry_at - datetime.now(timezone.utc)).total_seconds()),
                    )
                except (TypeError, ValueError, OverflowError):
                    pass
    return min(4.0, 0.25 * (2.0**attempt)) + random.uniform(0.0, 0.1)


def _payload(response: httpx.Response) -> Mapping[str, Any]:
    try:
        value = response.json()
    except ValueError:
        value = {}
    return value if isinstance(value, Mapping) else {}


class _SyncStream(AbstractContextManager[Iterator[MotionChunk]]):
    def __init__(self, context: Any) -> None:
        self._context = context
        self._response: httpx.Response | None = None

    def __enter__(self) -> Iterator[MotionChunk]:
        response = self._context.__enter__()
        self._response = response
        if response.is_error:
            response.read()
            error = error_from_response(
                response.status_code, _payload(response), response.headers.get("X-Request-ID")
            )
            self._context.__exit__(type(error), error, error.__traceback__)
            raise error
        return self._iterate(response)

    def _iterate(self, response: httpx.Response) -> Iterator[MotionChunk]:
        for item in iter_ndjson(response.iter_bytes()):
            if item.get("type") == "error":
                raise error_from_response(
                    500, {"error": item.get("error", item)}, response.headers.get("X-Request-ID")
                )
            if item.get("type") == "chunk":
                yield MotionChunk.from_dict(item)

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self._context.__exit__(exc_type, exc, tb)


class _AsyncStream(AbstractAsyncContextManager[AsyncIterator[MotionChunk]]):
    def __init__(self, context: Any) -> None:
        self._context = context

    async def __aenter__(self) -> AsyncIterator[MotionChunk]:
        response = await self._context.__aenter__()
        if response.is_error:
            await response.aread()
            error = error_from_response(
                response.status_code, _payload(response), response.headers.get("X-Request-ID")
            )
            await self._context.__aexit__(type(error), error, error.__traceback__)
            raise error

        async def iterate() -> AsyncIterator[MotionChunk]:
            async for item in aiter_ndjson(response.aiter_bytes()):
                if item.get("type") == "error":
                    raise error_from_response(
                        500,
                        {"error": item.get("error", item)},
                        response.headers.get("X-Request-ID"),
                    )
                if item.get("type") == "chunk":
                    yield MotionChunk.from_dict(item)

        return iterate()

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self._context.__aexit__(exc_type, exc, tb)


class _SyncBase:
    def __init__(self, client: httpx.Client, max_retries: int) -> None:
        self._client = client
        self._max_retries = max_retries

    def request(
        self, method: str, path: str, *, json: Any = None, idempotency_key: str | None = None
    ) -> Mapping[str, Any]:
        headers = {"Idempotency-Key": idempotency_key} if idempotency_key else {}
        retryable_method = method in {"GET", "HEAD"} or bool(idempotency_key)
        for attempt in range(self._max_retries + 1):
            response: httpx.Response | None = None
            try:
                response = self._client.request(method, path, json=json, headers=headers)
            except httpx.TimeoutException as exc:
                if not retryable_method or attempt >= self._max_retries:
                    raise APITimeoutError(
                        "Signify API request timed out", code="timeout", retryable=True
                    ) from exc
            except httpx.TransportError as exc:
                if not retryable_method or attempt >= self._max_retries:
                    raise APIConnectionError(
                        "Could not connect to the Signify API",
                        code="connection_error",
                        retryable=True,
                    ) from exc
            else:
                if response.status_code < 400:
                    return _payload(response)
                error = error_from_response(
                    response.status_code, _payload(response), response.headers.get("X-Request-ID")
                )
                if not (retryable_method and error.retryable and attempt < self._max_retries):
                    raise error
            time.sleep(_retry_delay(response, attempt))
        raise AssertionError("unreachable")


class _AsyncBase:
    def __init__(self, client: httpx.AsyncClient, max_retries: int) -> None:
        self._client = client
        self._max_retries = max_retries

    async def request(
        self, method: str, path: str, *, json: Any = None, idempotency_key: str | None = None
    ) -> Mapping[str, Any]:
        import asyncio

        headers = {"Idempotency-Key": idempotency_key} if idempotency_key else {}
        retryable_method = method in {"GET", "HEAD"} or bool(idempotency_key)
        for attempt in range(self._max_retries + 1):
            response: httpx.Response | None = None
            try:
                response = await self._client.request(method, path, json=json, headers=headers)
            except httpx.TimeoutException as exc:
                if not retryable_method or attempt >= self._max_retries:
                    raise APITimeoutError(
                        "Signify API request timed out", code="timeout", retryable=True
                    ) from exc
            except httpx.TransportError as exc:
                if not retryable_method or attempt >= self._max_retries:
                    raise APIConnectionError(
                        "Could not connect to the Signify API",
                        code="connection_error",
                        retryable=True,
                    ) from exc
            else:
                if response.status_code < 400:
                    return _payload(response)
                error = error_from_response(
                    response.status_code, _payload(response), response.headers.get("X-Request-ID")
                )
                if not (retryable_method and error.retryable and attempt < self._max_retries):
                    raise error
            await asyncio.sleep(_retry_delay(response, attempt))
        raise AssertionError("unreachable")


class CapabilitiesResource:
    def __init__(self, base: _SyncBase) -> None:
        self._base = base

    def retrieve(self) -> Capabilities:
        return Capabilities.from_dict(self._base.request("GET", "/v1/capabilities"))


class TextToSignResource:
    def __init__(self, base: _SyncBase, client: httpx.Client) -> None:
        self._base, self._client = base, client

    def generate(
        self, *, text: str, max_frames: int | None = None, idempotency_key: str | None = None
    ) -> TextToSignResult:
        key = idempotency_key or str(uuid.uuid4())
        payload = {"text": text, **({"max_frames": max_frames} if max_frames is not None else {})}
        return TextToSignResult.from_dict(
            self._base.request(
                "POST", "/v1/translations/text-to-sign", json=payload, idempotency_key=key
            )
        )

    def stream(
        self, *, text: str, max_frames: int | None = None, idempotency_key: str | None = None
    ) -> _SyncStream:
        key = idempotency_key or str(uuid.uuid4())
        payload = {"text": text, **({"max_frames": max_frames} if max_frames is not None else {})}
        return _SyncStream(
            self._client.stream(
                "POST",
                "/v1/translations/text-to-sign",
                json=payload,
                headers={"Accept": "application/x-ndjson", "Idempotency-Key": key},
            )
        )


class SignToTextResource:
    def __init__(self, base: _SyncBase) -> None:
        self._base = base

    def translate(
        self,
        *,
        frames: Sequence[Sequence[float]],
        fps: float,
        pose_format: str = "sign2text_features_v2.schema.v2",
        idempotency_key: str | None = None,
    ) -> SignToTextResult:
        key = idempotency_key or str(uuid.uuid4())
        payload = {"frames": [list(row) for row in frames], "fps": fps, "pose_format": pose_format}
        return SignToTextResult.from_dict(
            self._base.request(
                "POST", "/v1/translations/sign-to-text", json=payload, idempotency_key=key
            )
        )


class UsageResource:
    def __init__(self, base: _SyncBase) -> None:
        self._base = base

    def retrieve(self, *, period: str = "current_month") -> UsageSummary:
        if period != "current_month":
            raise ValueError("period must be 'current_month'")
        return UsageSummary.from_dict(
            self._base.request("GET", "/v1/usage/summary?period=current_month")
        )

    def list_events(self, *, limit: int = 20) -> UsageEventList:
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        return UsageEventList.from_dict(
            self._base.request("GET", f"/v1/usage/events?limit={limit}")
        )

    def estimate_text_to_sign(
        self, *, input_characters: int, output_frames: int, model_version: str | None = None
    ) -> UsageEstimate:
        payload: dict[str, Any] = {
            "operation": "text2sign",
            "input_characters": input_characters,
            "output_frames": output_frames,
        }
        if model_version is not None:
            payload["model_version"] = model_version
        return UsageEstimate.from_dict(
            self._base.request("POST", "/v1/usage/estimates", json=payload)
        )

    def estimate_sign_to_text(
        self, *, input_frames: int, model_version: str | None = None
    ) -> UsageEstimate:
        payload: dict[str, Any] = {
            "operation": "sign2text",
            "input_frames": input_frames,
        }
        if model_version is not None:
            payload["model_version"] = model_version
        return UsageEstimate.from_dict(
            self._base.request("POST", "/v1/usage/estimates", json=payload)
        )


class JobsResource:
    def __init__(self, base: _SyncBase) -> None:
        self._base = base

    def retrieve(self, job_id: str) -> AsyncJob:
        normalized = str(uuid.UUID(job_id))
        return AsyncJob.from_dict(self._base.request("GET", f"/v1/jobs/{normalized}"))


class AsyncCapabilitiesResource:
    def __init__(self, base: _AsyncBase) -> None:
        self._base = base

    async def retrieve(self) -> Capabilities:
        return Capabilities.from_dict(await self._base.request("GET", "/v1/capabilities"))


class AsyncTextToSignResource:
    def __init__(self, base: _AsyncBase, client: httpx.AsyncClient) -> None:
        self._base, self._client = base, client

    async def generate(
        self, *, text: str, max_frames: int | None = None, idempotency_key: str | None = None
    ) -> TextToSignResult:
        key = idempotency_key or str(uuid.uuid4())
        payload = {"text": text, **({"max_frames": max_frames} if max_frames is not None else {})}
        return TextToSignResult.from_dict(
            await self._base.request(
                "POST", "/v1/translations/text-to-sign", json=payload, idempotency_key=key
            )
        )

    def stream(
        self, *, text: str, max_frames: int | None = None, idempotency_key: str | None = None
    ) -> _AsyncStream:
        key = idempotency_key or str(uuid.uuid4())
        payload = {"text": text, **({"max_frames": max_frames} if max_frames is not None else {})}
        return _AsyncStream(
            self._client.stream(
                "POST",
                "/v1/translations/text-to-sign",
                json=payload,
                headers={"Accept": "application/x-ndjson", "Idempotency-Key": key},
            )
        )


class AsyncSignToTextResource:
    def __init__(self, base: _AsyncBase) -> None:
        self._base = base

    async def translate(
        self,
        *,
        frames: Sequence[Sequence[float]],
        fps: float,
        pose_format: str = "sign2text_features_v2.schema.v2",
        idempotency_key: str | None = None,
    ) -> SignToTextResult:
        key = idempotency_key or str(uuid.uuid4())
        payload = {"frames": [list(row) for row in frames], "fps": fps, "pose_format": pose_format}
        return SignToTextResult.from_dict(
            await self._base.request(
                "POST", "/v1/translations/sign-to-text", json=payload, idempotency_key=key
            )
        )


class AsyncUsageResource:
    def __init__(self, base: _AsyncBase) -> None:
        self._base = base

    async def retrieve(self, *, period: str = "current_month") -> UsageSummary:
        if period != "current_month":
            raise ValueError("period must be 'current_month'")
        return UsageSummary.from_dict(
            await self._base.request("GET", "/v1/usage/summary?period=current_month")
        )

    async def list_events(self, *, limit: int = 20) -> UsageEventList:
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        return UsageEventList.from_dict(
            await self._base.request("GET", f"/v1/usage/events?limit={limit}")
        )

    async def estimate_text_to_sign(
        self, *, input_characters: int, output_frames: int, model_version: str | None = None
    ) -> UsageEstimate:
        payload: dict[str, Any] = {
            "operation": "text2sign",
            "input_characters": input_characters,
            "output_frames": output_frames,
        }
        if model_version is not None:
            payload["model_version"] = model_version
        return UsageEstimate.from_dict(
            await self._base.request("POST", "/v1/usage/estimates", json=payload)
        )

    async def estimate_sign_to_text(
        self, *, input_frames: int, model_version: str | None = None
    ) -> UsageEstimate:
        payload: dict[str, Any] = {
            "operation": "sign2text",
            "input_frames": input_frames,
        }
        if model_version is not None:
            payload["model_version"] = model_version
        return UsageEstimate.from_dict(
            await self._base.request("POST", "/v1/usage/estimates", json=payload)
        )


class AsyncJobsResource:
    def __init__(self, base: _AsyncBase) -> None:
        self._base = base

    async def retrieve(self, job_id: str) -> AsyncJob:
        normalized = str(uuid.UUID(job_id))
        return AsyncJob.from_dict(await self._base.request("GET", f"/v1/jobs/{normalized}"))


class Signify:
    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float | httpx.Timeout = 30.0,
        max_retries: int = 2,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        key = _resolve_key(api_key)
        self._client = httpx.Client(
            base_url=base_url.rstrip("/"),
            headers=_headers(key, DEFAULT_API_VERSION),
            timeout=timeout,
            transport=transport,
        )
        base = _SyncBase(self._client, max(0, max_retries))
        self.capabilities = CapabilitiesResource(base)
        self.text_to_sign = TextToSignResource(base, self._client)
        self.sign_to_text = SignToTextResource(base)
        self.usage = UsageResource(base)
        self.jobs = JobsResource(base)

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> Signify:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def __repr__(self) -> str:
        return f"Signify(base_url={self._client.base_url!s})"


class AsyncSignify:
    def __init__(
        self,
        api_key: str | None = None,
        *,
        base_url: str = DEFAULT_BASE_URL,
        timeout: float | httpx.Timeout = 30.0,
        max_retries: int = 2,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        key = _resolve_key(api_key)
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            headers=_headers(key, DEFAULT_API_VERSION),
            timeout=timeout,
            transport=transport,
        )
        base = _AsyncBase(self._client, max(0, max_retries))
        self.capabilities = AsyncCapabilitiesResource(base)
        self.text_to_sign = AsyncTextToSignResource(base, self._client)
        self.sign_to_text = AsyncSignToTextResource(base)
        self.usage = AsyncUsageResource(base)
        self.jobs = AsyncJobsResource(base)

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> AsyncSignify:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()

    def __repr__(self) -> str:
        return f"AsyncSignify(base_url={self._client.base_url!s})"
