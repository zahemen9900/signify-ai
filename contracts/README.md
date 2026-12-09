# Contracts

Versioned, machine-readable contracts for the public Signify surfaces. The live
[OpenAPI document](https://api.signify-ai.org/openapi.json) is canonical; these snapshots let
integrators pin and diff a known version.

| File | What it describes |
| --- | --- |
| [`signify-public-api-2026-08-09.json`](./signify-public-api-2026-08-09.json) | OpenAPI 3.1 contract for the hosted commercial API. |
| [`signify-sdk-release.json`](./signify-sdk-release.json) | Public Python SDK release identity (name, version, API version, license). |
| [`signify-mcp-release.json`](./signify-mcp-release.json) | Hosted MCP beta identity, transport, limits, and tools. |

## API contract

- Base URL: `https://api.signify-ai.org`
- Authentication: bearer API key (`SignifyApiKey`)
- Current version: `2026-08-09`
- Canonical paths: `/v1/translations/text-to-sign` and `/v1/translations/sign-to-text`
- Compatibility aliases: `/v1/text-to-sign/generations` and `/v1/sign-to-text/translations`

The SDK release manifest and the SDK source are checked against this contract by
[`sdks/python/scripts/check_contract.py`](../sdks/python/scripts/check_contract.py).

## MCP contract

The hosted MCP server is `https://api.signify-ai.org/mcp`. It uses Streamable HTTP with a
stateless, per-request core and manual bearer authentication. The manifest lists the seven tools
exposed in the beta, their scopes, and the request limits. See the
[MCP quickstart](../examples/mcp) for a host shape and discovery request.

## What is not licensed here

These files describe public interfaces. They do not grant a license to model weights, training
data, the hosted service, or the Signify trademarks. See [`LICENSE`](../LICENSE),
[`LICENSE-docs`](../LICENSE-docs), and [`BRAND.md`](../BRAND.md).
