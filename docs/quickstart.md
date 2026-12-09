# Quickstart

This guide gets you from zero to a first Text2Sign response with the hosted Signify API. The
canonical integration guide is [signify-ai.org/developers/docs](https://www.signify-ai.org/developers/docs);
this page is the repository-side quickstart.

The hosted API is alpha. Limits, model versions, and response fields may change before 1.0.

## 1. Create an API key

1. Sign in at [signify-ai.org](https://www.signify-ai.org).
2. Open the [API key dashboard](https://www.signify-ai.org/developers/api-keys).
3. Accept the current Terms of Service and Privacy Notice.
4. Create a scoped key. The secret is shown once; store it in a secret manager or a local
   environment variable and revoke it when it is no longer needed.

Never commit an API key, paste one into a public issue, or expose it in browser-delivered code.

## 2. Set the environment

```bash
export SIGNIFY_API_KEY="your-api-key"
```

The API base URL is `https://api.signify-ai.org`. The current API contract version is
`2026-08-09`.

## 3. Generate motion from text

### curl

```bash
curl -sS https://api.signify-ai.org/v1/translations/text-to-sign \
  -H "Authorization: Bearer $SIGNIFY_API_KEY" \
  -H "Signify-API-Version: 2026-08-09" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(python3 -c 'import uuid; print(uuid.uuid4())')" \
  -d '{"text":"Good morning"}' \
  -o text-to-sign.json
```

The response contains native SMPL-X frames (`smplx_params_v1`), a `generation_id`,
`pose_format`, `pose_schema_version`, and duration metadata. Inspect the schema version before
assuming a frame width.

### Python SDK

```bash
pip install --pre signify-ai
```

```python
from signify_ai import Signify

with Signify() as client:
    result = client.text_to_sign.generate(text="Good morning")
    print(result.generation_id)
    print(result.pose_format)
    print(result.duration_seconds)
```

For structured streaming:

```python
with Signify() as client:
    with client.text_to_sign.stream(text="Good morning") as chunks:
        for chunk in chunks:
            print(chunk.index, chunk.start_frame, chunk.end_frame)
```

## 4. Translate sign frames to text

Sign2Text accepts already-extracted Sign2Text V2 regional-landmark frames (383-D). It does not
accept webcam video, extract landmarks, or run camera capture. The backend retains a 540-D
`mediapipe540` compatibility path for earlier alpha clients; prefer the V2 schema.

```python
translation = client.sign_to_text.translate(
    frames=frames,  # N x 383 finite features
    fps=15.0,
    pose_format="sign2text_features_v2.schema.v2",
)

print(translation.status)
print(translation.text)
print(translation.quality_label)
print(translation.failure_reason)
```

`confidence` is model-similarity evidence, not calibrated accuracy. Calibrated fields are null
unless an immutable signer-disjoint calibration artifact is active for the exact model version.
Use `status`, `quality_label`, `failure_reason`, and `alternatives` when deciding whether to
surface a result.

## 5. Connect an MCP host

The hosted MCP server is at `https://api.signify-ai.org/mcp`. It uses Streamable HTTP with a
stateless, per-request core. Authenticate with a scoped API key.

Generic host configuration shape:

```json
{
  "name": "signify",
  "transport": "streamable-http",
  "url": "https://api.signify-ai.org/mcp",
  "headers": {
    "Authorization": "Bearer ${SIGNIFY_API_KEY}"
  }
}
```

MCP hosts use different field names and environment-variable interpolation rules. Enter the
endpoint as a remote Streamable HTTP server and configure the Authorization header in that
host's secret or header UI. Do not paste a key into a committed JSON file.

Optional stateless discovery request:

```bash
curl --request POST "https://api.signify-ai.org/mcp" \
  --header "Authorization: Bearer ${SIGNIFY_API_KEY}" \
  --header "Accept: application/json, text/event-stream" \
  --header "Content-Type: application/json" \
  --header "MCP-Protocol-Version: 2026-07-28" \
  --header "Mcp-Method: server/discover" \
  --data '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "server/discover",
    "params": {
      "_meta": {
        "io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientCapabilities": {},
        "io.modelcontextprotocol/clientInfo": {
          "name": "my-signify-client",
          "version": "1.0.0"
        }
      }
    }
  }'
```

The current MCP beta exposes these tools: `generate_sign`, `transcribe_sign`,
`get_translation_status`, `get_translation`, `replay_generated_sign`, `list_models`, and `get_job`.
OAuth discovery and dynamic client registration are not implemented; use a manual bearer key.

## 6. Keep builds reproducible

- Pin the SDK version and send the API contract version you tested against.
- Persist `request_id`, `model_version`, and `pose_schema_version` with derived outputs.
- Use an opaque random idempotency key for POST retries. Do not derive it from prompts or pose
  payloads.
- Read capability and usage metadata at runtime instead of hardcoding alpha limits.

## Next

- [API notes](./api.md)
- [Examples](../examples)
- [Contracts](../contracts)
- [FAQ](./faq.md)
- [OpenAPI](https://api.signify-ai.org/openapi.json)
- [Developer documentation](https://www.signify-ai.org/developers/docs)

> **Evidence boundary.** A successful API call, a valid SMPL-X render, or a non-zero motion
> sequence does not prove linguistic correctness. Read the [research index](../research/README.md)
> before making language-quality claims.
