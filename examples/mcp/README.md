# MCP quickstart

The hosted Signify MCP server is live in beta:

```
Endpoint:    https://api.signify-ai.org/mcp
Transport:   Streamable HTTP
Architecture: stateless per request
Auth:        Authorization: Bearer <Signify API key>
Protocol:    2026-07-28
```

OAuth discovery, dynamic client registration, and one-click authorization are not implemented.
Use a scoped API key and store it in your MCP host's secret or header UI. Do not paste a key into a
committed JSON file.

## Generic host shape

[`signify.mcp.json`](./signify.mcp.json) is a host-agnostic shape. MCP hosts use different field
names and environment-variable interpolation rules, so adapt it to your host rather than assuming
it is a drop-in configuration file.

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

## Discovery request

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

## Tools exposed in the beta

| Tool | Scope | Purpose |
| --- | --- | --- |
| `generate_sign` | `text2sign:generate` | Generate native SMPL-X motion for exact English text. |
| `transcribe_sign` | `sign2text:translate` | Translate already-extracted Sign2Text V2 regional-landmark frames with abstention metadata. |
| `get_translation_status` | `text2sign:generate` | Read status while a generation remains in the bounded process replay cache. |
| `get_translation` | `text2sign:generate` | Read a generation through the stable translation tool name. |
| `replay_generated_sign` | `text2sign:generate` | Replay a completed generation from the bounded process cache. |
| `list_models` | Authenticated key | List deployed experimental translation capabilities. |
| `get_job` | `jobs:read` | Read a tenant-bound asynchronous job without implying executor success. |

The server exposes tools only; no MCP resources or prompts are currently advertised. Generated
replay payloads are encrypted in private object storage. The replay cache is bounded; it is not a
permanent motion archive.

## Boundaries

- `transcribe_sign` accepts already-extracted pose frames. It does not accept webcam video or run
  camera capture.
- Model output is not a certified interpretation. A confidence value is a model-similarity proxy,
  not calibrated translation accuracy.
- A successful tool call or valid SMPL-X render does not prove linguistic correctness.
- Request limits: 4,096 text characters, 512 frames, 240 source fps, 6 MiB request body.

See the versioned manifest at [`contracts/signify-mcp-release.json`](../../contracts/signify-mcp-release.json)
and the canonical [developer documentation](https://www.signify-ai.org/developers/docs).
