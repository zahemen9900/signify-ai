# Signify AI Python SDK

Experimental Python client for the hosted Signify Ghanaian Sign Language API.

This directory mirrors the published `signify-ai` package in the public Signify repository. The
hosted API, models, training code, and datasets are not part of this repository.

```bash
pip install --pre signify-ai
export SIGNIFY_API_KEY="your-api-key"
```

Create and revoke scoped keys from the Signify dashboard after accepting the
current Terms and Privacy Notice. A newly created secret is shown once. Store it
in a secret manager or local environment variable; it cannot be retrieved later.

```python
from signify_ai import Signify

with Signify() as client:
    result = client.text_to_sign.generate(text="Good morning")
    print(result.pose_format, result.duration_seconds)
```

Async usage:

```python
from signify_ai import AsyncSignify

async with AsyncSignify() as client:
    result = await client.text_to_sign.generate(text="Welcome")
```

Streaming does not buffer the full motion:

```python
with Signify() as client:
    with client.text_to_sign.stream(text="Good morning") as chunks:
        for chunk in chunks:
            print(chunk.index, chunk.start_frame, chunk.end_frame)
```

Sign-to-text accepts finite frame vectors and explicit metadata:

```python
translation = client.sign_to_text.translate(
    frames=frames,
    fps=15.0,
    pose_format="sign2text_features_v2.schema.v2",
)
```

The source candidate can parse durable asynchronous job status:

```python
job = client.jobs.retrieve("55d282d8-603f-41f3-a1df-381c8b557c03")
print(job.status, job.failure_code)
```

This job surface is not deployed to the hosted alpha yet. It is intended for
approved long-running batch, render, and export work; interactive inference
continues to use the synchronous or streamed translation methods above.

Server-rated preview compute usage is available as exact `Decimal` CU values:

```python
summary = client.usage.retrieve(period="current_month")
events = client.usage.list_events(limit=20)
estimate = client.usage.estimate_text_to_sign(
    input_characters=12,
    output_frames=128,
)
print(summary.consumed, estimate.compute_units)
```

The server stores integer milli-CUs (`1 CU = 1,000 mCU`); the SDK converts those
integers to `Decimal`. `cu-preview-v0` is non-billable shadow metering. Remaining
units are a concurrent post-settlement snapshot, not an accounting statement.

The constructor argument takes precedence over `SIGNIFY_API_KEY`. Both sync and
async clients support custom `base_url`, timeout, retry count, and `httpx`
transport values for testing. POST retries require an idempotency key; generated
SDK operations create one automatically. Rate-limit responses respect
`Retry-After` and expose `request_id` on typed exceptions.

```python
from signify_ai import RateLimitError, Signify, SignifyError

try:
    result = Signify(timeout=45.0, max_retries=2).text_to_sign.generate(
        text="Good morning",
        idempotency_key="your-stable-request-uuid",
    )
except RateLimitError as exc:
    print(exc.code, exc.request_id, exc.retryable)
except SignifyError as exc:
    print(exc.code, exc.request_id)
```

The service returns `RateLimit-Limit`, `RateLimit-Remaining`, and
`RateLimit-Reset` where applicable, plus `Retry-After` when a request can be
retried. The public alpha has conservative request, daily quota, and concurrent
inference limits because the current hosted worker is CPU-bound.

Core results are immutable Python values. Install `signify-ai[numpy]` and call
`result.to_numpy()` for a `float32` array.

## Versioning and data use

The SDK version, `Signify-API-Version`, hosted model version, and pose-schema
version are independent. This candidate sends API contract version `2026-08-09`.
Capability responses report the effective hosted data-use policy. Public-alpha
payload-improvement retention is disabled. Contracted organization opt-out is
server-enforced; an SDK flag cannot override organization policy.

Raw payload-improvement storage and unrestricted onboarding are disabled for
this release candidate until the legal notices, retention schedule, deletion
workflow, and governed encrypted store are approved. Operational usage metadata
does not include raw prompts, pose arrays, outputs, or API-key secrets. To make
safe idempotent retries possible, the hosted API keeps an encrypted response
replay entry for a bounded period (24 hours by default); this is separate from
usage events and is automatically expired.

Runtime latency, CPU/GPU time, host load, cold starts and retries never increase
the customer CU value. They are internal calibration telemetry only. The
pre-release wall-clock `billable_compute_units` field was removed before public
usage; it is not part of this contract.

This client is alpha software. Compatibility may change before 1.0. Handle
`SignifyError` subclasses and pin versions for production experiments.

## Security

Never commit API keys. Rotate a key immediately if it is exposed. Report security
issues through [GitHub private vulnerability
reporting](https://github.com/zahemen9900/signify-ai/security/advisories/new); do not open a
public exploit issue.

## License boundary

Apache-2.0 covers only this SDK client. Use of the hosted API is governed by the
Signify Terms of Service. This package grants no model license, model weights,
inference implementation, trademark rights, licensed avatar/reconstruction assets,
or proprietary server rights.
