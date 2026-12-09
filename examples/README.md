# Examples

Small, copyable integrations for the hosted Signify API. None of these examples contain a real
credential. Set `SIGNIFY_API_KEY` in your environment first.

| Example | What it shows |
| --- | --- |
| [`curl/capabilities.sh`](./curl/capabilities.sh) | Discover live capabilities and active models. |
| [`curl/text-to-sign.sh`](./curl/text-to-sign.sh) | Generate native SMPL-X motion with `curl`. |
| [`curl/sign-to-text.sh`](./curl/sign-to-text.sh) | Translate a JSON file of Sign2Text V2 regional-landmark frames. |
| [`python/capabilities.py`](./python/capabilities.py) | Read capability and model metadata with the SDK. |
| [`python/text_to_sign.py`](./python/text_to_sign.py) | Generate motion and print result metadata. |
| [`python/sign_to_text.py`](./python/sign_to_text.py) | Translate frames and inspect abstention metadata. |
| [`javascript/text-to-sign.mjs`](./javascript/text-to-sign.mjs) | Use the API from Node 18+. |
| [`mcp/`](./mcp) | Connect a Streamable HTTP MCP host. |

## Setup

```bash
export SIGNIFY_API_KEY="your-api-key"
```

Create a key in the [developer dashboard](https://www.signify-ai.org/developers/api-keys) after
accepting the current Terms and Privacy Notice. The secret is shown once.

For the Python examples:

```bash
python -m venv .venv
source .venv/bin/activate
pip install --pre signify-ai
```

## Boundaries

- These examples demonstrate integration shape, not translation quality.
- A successful call, a valid SMPL-X render, or non-zero motion is not evidence of linguistic
  correctness.
- Never commit a key, paste one into an issue, or expose one in browser-delivered code.
- The hosted API is alpha. Pin the SDK and send the API contract version you tested against.
