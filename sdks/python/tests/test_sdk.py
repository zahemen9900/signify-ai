from __future__ import annotations

import json
import math
from decimal import Decimal

import httpx
import pytest

from signify_ai import (
    APIConnectionError,
    APITimeoutError,
    AsyncSignify,
    AuthenticationError,
    ComputeQuotaExceededError,
    ConfigurationError,
    ConflictError,
    FeatureUnavailableError,
    InternalServerError,
    PermissionDeniedError,
    QuotaExceededError,
    RateLimitError,
    Signify,
    SignToTextResult,
    StreamError,
    TextToSignResult,
    UpstreamInferenceError,
    ValidationError,
)


def response_payload() -> dict:
    return {
        "generation_id": "gen_123",
        "poses": [[0.0] * 182, [0.1] * 182],
        "pose_format": "smplx_params_v1",
        "pose_schema_version": "smplx_params_v1",
        "source_fps": 10.0,
        "output_fps": 10.0,
        "duration_seconds": 0.2,
        "request": {"request_id": "req_123", "api_version": "2026-08-09", "model_version": "v1"},
        "usage": {
            "input_characters": 4,
            "output_frames": 2,
            "meter_version": "cu-preview-v0",
            "meter_definition_hash": "a" * 64,
            "compute_units_milli": 1255,
            "compute_units_remaining_milli": 8745,
            "compute_units_reset_at": "2026-09-01T00:00:00Z",
            "billable": False,
            "observed_inference_seconds": 0.5,
        },
    }


def test_missing_key_and_precedence(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SIGNIFY_API_KEY", raising=False)
    with pytest.raises(ConfigurationError):
        Signify()
    monkeypatch.setenv("SIGNIFY_API_KEY", "env-secret")
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.headers["Authorization"])
        return httpx.Response(200, json={"api_version": "2026-08-07", "capabilities": []})

    with Signify("explicit-secret", transport=httpx.MockTransport(handler)) as client:
        client.capabilities.retrieve()
        assert "explicit-secret" not in repr(client)
    assert seen == ["Bearer explicit-secret"]


def test_sync_generate_headers_parse_and_close() -> None:
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        return httpx.Response(200, json=response_payload())

    client = Signify(
        "secret", base_url="https://staging.example", transport=httpx.MockTransport(handler)
    )
    result = client.text_to_sign.generate(text="test", idempotency_key="idem_1")
    assert isinstance(result, TextToSignResult)
    assert result.request.request_id == "req_123"
    assert result.poses[0] == (0.0,) * 182
    assert requests[0].url == httpx.URL("https://staging.example/v1/translations/text-to-sign")
    assert requests[0].headers["Signify-API-Version"] == "2026-08-09"
    assert requests[0].headers["Idempotency-Key"] == "idem_1"
    assert "signify-ai-python/0.1.0a4" in requests[0].headers["User-Agent"]
    assert result.usage.compute_units == Decimal("1.255")
    assert result.usage.compute_units_remaining == Decimal("8.745")
    assert not hasattr(result.usage, "billable_compute_units")
    client.close()
    assert client._client.is_closed


def test_jobs_resource_retrieves_durable_status() -> None:
    job_id = "55d282d8-603f-41f3-a1df-381c8b557c03"

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == f"/v1/jobs/{job_id}"
        return httpx.Response(
            200,
            json={
                "job_id": job_id,
                "type": "render",
                "status": "failed",
                "input_asset_ids": ["04dc6a71-ea3b-4e39-b9fe-66c7c8de7af9"],
                "parameters": {"format": "glb"},
                "output_asset_id": None,
                "attempts": 1,
                "failure_code": "executor_not_configured",
                "project_id": "default",
                "environment": "test",
                "created_at": "2026-08-12T07:00:00+00:00",
                "updated_at": "2026-08-12T07:01:00+00:00",
            },
        )

    with Signify("secret", transport=httpx.MockTransport(handler)) as client:
        job = client.jobs.retrieve(job_id)
    assert job.status == "failed"
    assert job.parameters == {"format": "glb"}
    assert job.failure_code == "executor_not_configured"


@pytest.mark.asyncio
async def test_async_jobs_resource_parity() -> None:
    job_id = "55d282d8-603f-41f3-a1df-381c8b557c03"

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "job_id": job_id,
                "type": "export",
                "status": "queued",
                "input_asset_ids": [],
                "parameters": {},
                "attempts": 0,
                "project_id": "default",
                "environment": "test",
                "created_at": "2026-08-12T07:00:00+00:00",
                "updated_at": "2026-08-12T07:00:00+00:00",
            },
        )

    async with AsyncSignify("secret", transport=httpx.MockTransport(handler)) as client:
        job = await client.jobs.retrieve(job_id)
    assert job.type == "export"
    assert job.status == "queued"


@pytest.mark.asyncio
async def test_async_client_and_context_cleanup() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=response_payload())

    client = AsyncSignify("secret", transport=httpx.MockTransport(handler))
    async with client:
        result = await client.text_to_sign.generate(text="hello")
        assert result.generation_id == "gen_123"
    assert client._client.is_closed


def test_usage_resource_decimal_models_and_safe_requests() -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        if request.url.path.endswith("/summary"):
            return httpx.Response(
                200,
                json={
                    "billing_subject": "org_public",
                    "period": "current_month",
                    "period_start": "2026-08-01T00:00:00Z",
                    "reset_at": "2026-09-01T00:00:00Z",
                    "meter_version": "cu-preview-v0",
                    "granted_mcu": 10000,
                    "reserved_mcu": 500,
                    "consumed_mcu": 1255,
                    "adjusted_mcu": 0,
                    "remaining_mcu": 8245,
                    "billable": False,
                    "enforcement_enabled": False,
                    "remaining_is_concurrent_snapshot": True,
                },
            )
        if request.url.path.endswith("/events"):
            return httpx.Response(
                200,
                json={
                    "data": [
                        {
                            "meter_event_id": "meter_1",
                            "request_id": "req_1",
                            "operation": "text2sign",
                            "model_version": "local-native",
                            "meter_version": "cu-preview-v0",
                            "meter_definition_hash": "a" * 64,
                            "compute_units_milli": 1255,
                            "billable": False,
                            "status": "settled",
                            "input_characters": 4,
                            "input_frames": 0,
                            "output_frames": 2,
                            "created_at": "2026-08-09T00:00:00Z",
                        }
                    ],
                    "has_more": False,
                },
            )
        return httpx.Response(
            200,
            json={
                "operation": "sign2text",
                "model_version": "007",
                "meter_version": "cu-preview-v0",
                "meter_definition_hash": "a" * 64,
                "compute_units_milli": 692,
                "billable": False,
                "dimensions": {"input_frames": 64},
            },
        )

    with Signify("secret", transport=httpx.MockTransport(handler)) as client:
        summary = client.usage.retrieve()
        events = client.usage.list_events(limit=1)
        estimate = client.usage.estimate_sign_to_text(input_frames=64)
    assert summary.consumed == Decimal("1.255")
    assert summary.remaining == Decimal("8.245")
    assert events.data[0].compute_units == Decimal("1.255")
    assert estimate.compute_units == Decimal("0.692")
    assert all("secret" not in value for value in seen)


@pytest.mark.asyncio
async def test_async_usage_parity() -> None:
    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "operation": "text2sign",
                "model_version": "local-native",
                "meter_version": "cu-preview-v0",
                "meter_definition_hash": "a" * 64,
                "compute_units_milli": 284,
                "billable": False,
                "dimensions": {"input_characters": 5, "output_frames": 2},
            },
        )

    async with AsyncSignify("secret", transport=httpx.MockTransport(handler)) as client:
        result = await client.usage.estimate_text_to_sign(input_characters=5, output_frames=2)
    assert result.compute_units == Decimal("0.284")


@pytest.mark.parametrize(
    ("status", "kind", "code", "expected"),
    [
        (401, "authentication_error", "invalid_api_key", AuthenticationError),
        (403, "permission_error", "insufficient_scope", PermissionDeniedError),
        (409, "conflict_error", "idempotency_conflict", ConflictError),
        (422, "validation_error", "invalid_request", ValidationError),
        (429, "rate_limit_error", "rate_limit_exceeded", RateLimitError),
        (429, "quota_error", "quota_exceeded", QuotaExceededError),
        (429, "quota_error", "compute_quota_exceeded", ComputeQuotaExceededError),
        (503, "feature_unavailable_error", "capability_unavailable", FeatureUnavailableError),
        (502, "upstream_inference_error", "generation_failed", UpstreamInferenceError),
        (500, "internal_server_error", "internal_error", InternalServerError),
    ],
)
def test_error_categories(status: int, kind: str, code: str, expected: type[BaseException]) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            status,
            json={
                "error": {
                    "type": kind,
                    "code": code,
                    "message": "no",
                    "request_id": "req_e",
                    "retryable": False,
                }
            },
        )

    with (
        Signify("secret", transport=httpx.MockTransport(handler), max_retries=0) as client,
        pytest.raises(expected) as caught,
    ):
        client.text_to_sign.generate(text="hello")
    if hasattr(caught.value, "request_id"):
        assert caught.value.request_id == "req_e"


def test_non_idempotent_post_not_retried_and_idempotent_retry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("signify_ai._client.time.sleep", lambda _: None)
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(
                503,
                json={
                    "error": {"type": "internal_server_error", "message": "busy", "retryable": True}
                },
            )
        return httpx.Response(200, json=response_payload())

    client = Signify("secret", transport=httpx.MockTransport(handler), max_retries=1)
    with pytest.raises(InternalServerError):
        client.text_to_sign._base.request(
            "POST", "/v1/translations/text-to-sign", json={"text": "x"}
        )
    assert calls == 1
    calls = 0
    assert client.text_to_sign.generate(text="x", idempotency_key="safe").generation_id == "gen_123"
    assert calls == 2
    client.close()


def test_retry_after_is_respected_for_idempotent_post(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    delays: list[float] = []
    monkeypatch.setattr("signify_ai._client.time.sleep", delays.append)
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(
                429,
                headers={"Retry-After": "2"},
                json={
                    "error": {
                        "type": "rate_limit_error",
                        "code": "rate_limit_exceeded",
                        "message": "slow down",
                        "retryable": True,
                    }
                },
            )
        return httpx.Response(200, json=response_payload())

    with Signify("secret", transport=httpx.MockTransport(handler), max_retries=1) as client:
        client.text_to_sign.generate(text="x", idempotency_key="safe")
    assert delays == [2.0]


def test_timeout_and_connection_error() -> None:
    def timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("slow", request=request)

    with (
        Signify("secret", transport=httpx.MockTransport(timeout), max_retries=0) as client,
        pytest.raises(APITimeoutError),
    ):
        client.capabilities.retrieve()

    def disconnected(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("down", request=request)

    with (
        Signify("secret", transport=httpx.MockTransport(disconnected), max_retries=0) as client,
        pytest.raises(APIConnectionError),
    ):
        client.capabilities.retrieve()


def test_ndjson_arbitrary_boundaries_and_early_close() -> None:
    records = [
        {"type": "meta", "generation_id": "gen"},
        {
            "type": "chunk",
            "generation_id": "gen",
            "index": 0,
            "start_frame": 0,
            "end_frame": 0,
            "poses": [[0.0] * 182],
            "pose_format": "smplx_params_v1",
            "pose_schema_version": "smplx_params_v1",
            "fps": 10,
            "done": True,
        },
        {"type": "done"},
    ]
    raw = b"".join(json.dumps(item).encode() + b"\n" for item in records)

    class Chunks(httpx.SyncByteStream):
        def __iter__(self):
            for index in range(0, len(raw), 7):
                yield raw[index : index + 7]

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, stream=Chunks(), headers={"Content-Type": "application/x-ndjson"}
        )

    with (
        Signify("secret", transport=httpx.MockTransport(handler)) as client,
        client.text_to_sign.stream(text="hello") as chunks,
    ):
        first = next(chunks)
        assert first.poses[0] == (0.0,) * 182
        assert first.done is True


def test_malformed_truncated_stream() -> None:
    class Broken(httpx.SyncByteStream):
        def __iter__(self):
            yield b'{"type":"chunk"'

    with (
        Signify(
            "secret",
            transport=httpx.MockTransport(lambda request: httpx.Response(200, stream=Broken())),
        ) as client,
        client.text_to_sign.stream(text="x") as chunks,
        pytest.raises(StreamError),
    ):
        list(chunks)


@pytest.mark.asyncio
async def test_async_ndjson_stream_and_early_close() -> None:
    record = {
        "type": "chunk",
        "generation_id": "gen",
        "index": 0,
        "start_frame": 0,
        "end_frame": 0,
        "poses": [[0.0] * 182],
        "pose_format": "smplx_params_v1",
        "pose_schema_version": "smplx_params_v1",
        "fps": 10,
    }
    raw = json.dumps(record).encode() + b"\n"

    class AsyncChunks(httpx.AsyncByteStream):
        async def __aiter__(self):
            for index in range(0, len(raw), 5):
                yield raw[index : index + 5]

    async def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            stream=AsyncChunks(),
            headers={"Content-Type": "application/x-ndjson"},
        )

    async with (
        AsyncSignify("secret", transport=httpx.MockTransport(handler)) as client,
        client.text_to_sign.stream(text="hello") as chunks,
    ):
        first = await anext(chunks)
        assert first.generation_id == "gen"


def test_empty_and_nonfinite_motion_validation() -> None:
    empty = response_payload()
    empty["poses"] = []
    assert TextToSignResult.from_dict(empty).poses == ()
    bad = response_payload()
    bad["poses"] = [[math.nan]]
    with pytest.raises(ValueError):
        TextToSignResult.from_dict(bad)
    wrong_shape = response_payload()
    wrong_shape["poses"] = [[0.0] * 181]
    with pytest.raises(ValueError, match="requires 182"):
        TextToSignResult.from_dict(wrong_shape)


def test_optional_numpy_conversion() -> None:
    result = TextToSignResult.from_dict(response_payload())
    array = result.to_numpy()
    assert array.shape == (2, 182)
    assert str(array.dtype) == "float32"


def test_sign2text_calibration_fields_are_optional_and_typed() -> None:
    base = {
        "translation_id": "stt_123",
        "text": "Good morning",
        "confidence": 0.81,
        "request": {"request_id": "req_123", "api_version": "2026-08-09"},
    }
    uncalibrated = SignToTextResult.from_dict(base)
    assert uncalibrated.calibrated_probability is None
    calibrated = SignToTextResult.from_dict(
        {
            **base,
            "calibrated_probability": 0.73,
            "calibration_version": "cal-v1",
            "calibration_recommendation": "review",
        }
    )
    assert calibrated.calibrated_probability == 0.73
    assert calibrated.calibration_version == "cal-v1"
    assert calibrated.calibration_recommendation == "review"
