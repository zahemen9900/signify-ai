# API notes

The canonical machine-readable contract is the live OpenAPI document at
[api.signify-ai.org/openapi.json](https://api.signify-ai.org/openapi.json). The versioned snapshot
in this repository is [`contracts/signify-public-api-2026-08-09.json`](../contracts/signify-public-api-2026-08-09.json).

## Base URL and authentication

```
https://api.signify-ai.org
```

Every commercial endpoint uses a bearer API key:

```http
Authorization: Bearer <SIGNIFY_API_KEY>
```

Create and revoke scoped keys in the [developer dashboard](https://www.signify-ai.org/developers/api-keys)
after accepting the current Terms and Privacy Notice. A new secret is shown once; it cannot be
retrieved later.

## Versioning

Send the contract version you tested against:

```http
Signify-API-Version: 2026-08-09
```

The SDK version, API contract version, hosted model version, and pose-schema version are
independent. Persist the identifiers that matter for reproducibility. The SDK release identity is
in [`contracts/signify-sdk-release.json`](../contracts/signify-sdk-release.json).

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/v1/capabilities` | Discover live service, model, pose-format, and data-use metadata. |
| `GET` | `/v1/models/active` | Read deployed experimental model metadata. |
| `POST` | `/v1/translations/text-to-sign` | Generate native SMPL-X motion from English text. |
| `POST` | `/v1/translations/sign-to-text` | Translate already-extracted Sign2Text V2 regional-landmark frames. |
| `GET` | `/v1/usage/summary` | Read the current preview compute summary. |
| `GET` | `/v1/usage/events` | List preview compute events. |
| `POST` | `/v1/usage/estimates` | Estimate preview compute for an operation. |
| `GET` | `/v1/jobs/{job_id}` | Read a durable job in the commercial contract. |

The earlier `/v1/text-to-sign/generations` and `/v1/sign-to-text/translations` paths remain
server-side compatibility aliases. Prefer `/v1/translations/*` for new integrations.

The durable job read surface is defined in the contract. Check capability metadata before relying
on it in the hosted alpha; interactive inference uses the synchronous or streamed translation
methods.

## Request notes

### Text2Sign

```json
{
  "text": "Good morning",
  "max_frames": 128
}
```

`text` is required, 1–4096 characters. `max_frames` is optional, 1–512. The response uses the
native `smplx_params_v1` schema: 182 finite values per frame. Always inspect `pose_schema_version`;
do not assume the width will remain fixed.

### Sign2Text

```json
{
  "frames": [[0.0, 0.0, 0.0]],
  "fps": 15.0,
  "pose_format": "sign2text_features_v2.schema.v2"
}
```

`frames` is required, 1–512 frames, where each frame is a finite vector. The canonical V2 wire
format is a 383-D regional-landmark vector: body (33×4), left hand (21×3), right hand (21×3),
mouth/face (40×3), presence (4), and `timestamp_s` (1). The three-value frame above is a shape
illustration only; a real frame must contain 383 finite values and does not, by itself, encode
meaningful signing.

The backend retains a 540-D `mediapipe540` compatibility path for earlier alpha clients. Prefer
the V2 schema for new integrations, and check capability metadata at runtime.

The response is `english_text_v1` with `status`, `alternatives`, `quality_label`,
`failure_reason`, `confidence`, and confidence semantics. `confidence` is a model-similarity proxy,
not calibrated translation accuracy.

## Idempotency and retries

POST endpoints accept an optional `Idempotency-Key` header. The SDK creates one automatically when
it is omitted. Supply a stable opaque key when coordinating retries across process boundaries. The
same key and payload replay the cached response during the retention window; a different payload
with the same key raises a conflict.

Do not derive idempotency keys from prompts or raw pose payloads. Use a random UUID.

## Errors and limits

- Authentication and scope failures return `401` or `403`.
- Validation failures return `422`.
- Idempotency conflicts return `409`.
- Rate limits return `429` with `Retry-After` where applicable.
- Unavailable capacity may return a retryable `503`.

The public alpha applies conservative request, daily quota, and concurrency limits because the
hosted worker is CPU-bound. Read stable response metadata or the [developer
documentation](https://www.signify-ai.org/developers/docs) instead of hardcoding numbers.

The SDK exposes typed exceptions and a `request_id`. Include the `request_id` when reporting a
failed call; never include the API key or raw sensitive payload.

## MCP

The hosted MCP server is `https://api.signify-ai.org/mcp` (Streamable HTTP, stateless per request,
manual bearer authentication). The versioned manifest is
[`contracts/signify-mcp-release.json`](../contracts/signify-mcp-release.json). The current beta
exposes tools only; no MCP resources or prompts are advertised. See the [quickstart](./quickstart.md#5-connect-an-mcp-host)
for a generic host shape and a discovery request.

## Data use

Capability responses report the effective hosted data-use policy. Organization opt-out is enforced
on the server. Operational usage metadata excludes raw prompts, pose arrays, outputs, and API-key
secrets. Encrypted response replay is stored separately and expires automatically.

These are bounded implementation statements, not broader compliance, biometric-safety, or deletion
guarantees. Read the [Privacy Notice](https://www.signify-ai.org/privacy) and [Terms of
Service](https://www.signify-ai.org/terms).

## Evidence boundary

API availability, valid motion, and proxy confidence are not translation accuracy. Read the
[research index](../research/README.md) before making language-quality claims.
