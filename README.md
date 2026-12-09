<div align="center">
  <img src="./assets/readme-banner.png" alt="Signify — language lives in movement. A Ghana-first platform exploring Ghanaian Sign Language, English text, and expressive digital motion." width="100%" />
</div>

<p align="center">
  <a href="https://www.signify-ai.org"><img alt="Website" src="https://img.shields.io/badge/website-signify--ai.org-2454ff?style=flat-square&labelColor=11110f"></a>
  <a href="https://www.signify-ai.org/research"><img alt="Research" src="https://img.shields.io/badge/research-evidence%20over%20spectacle-e8a72b?style=flat-square&labelColor=11110f"></a>
  <a href="https://api.signify-ai.org/openapi.json"><img alt="API" src="https://img.shields.io/badge/API-2026--08--09-2454ff?style=flat-square&labelColor=11110f"></a>
  <a href="https://pypi.org/project/signify-ai/"><img alt="Python SDK" src="https://img.shields.io/badge/SDK-0.1.0a4-2454ff?style=flat-square&labelColor=11110f"></a>
  <a href="./LICENSE"><img alt="Code license" src="https://img.shields.io/badge/code%20license-Apache--2.0-1d9d62?style=flat-square&labelColor=11110f"></a>
</p>

<h1 align="center">Signify</h1>

<p align="center">
  <strong>Language lives in movement.</strong><br />
  A Ghana-first accessibility platform and active research prototype exploring communication
  between Ghanaian Sign Language, English text, and expressive digital motion.
</p>

<p align="center">
  <a href="https://www.signify-ai.org"><strong>Website</strong></a> ·
  <a href="https://www.signify-ai.org/research"><strong>Research</strong></a> ·
  <a href="https://www.signify-ai.org/developers/docs"><strong>Developer docs</strong></a> ·
  <a href="https://pypi.org/project/signify-ai/"><strong>Python SDK</strong></a>
</p>

---

## Start here

| I want to… | Go to |
| --- | --- |
| Understand the product | [signify-ai.org](https://www.signify-ai.org) |
| Read the evidence and its limits | [Research portal](https://www.signify-ai.org/research) |
| Build with the hosted API | [Developer docs](https://www.signify-ai.org/developers/docs) · [OpenAPI](https://api.signify-ai.org/openapi.json) |
| Install the Python client | [PyPI](https://pypi.org/project/signify-ai/) · [`sdks/python`](./sdks/python) |
| Connect an agent over MCP | [MCP quickstart](./examples/mcp) |
| Pin a versioned contract | [`contracts/`](./contracts) |
| Read a published study | [Research index](./research/README.md) |
| Use the sampled public dataset | [signtalk-gh-sampled](https://huggingface.co/datasets/zahemen9900/signtalk-gh-sampled) |

## Two directions

### Sign2Text

Already-extracted Sign2Text V2 regional-landmark frames (383-D) → English text, with abstention,
alternatives, and confidence metadata. The hosted service is experimental. Its confidence is a
model-similarity proxy, not calibrated translation accuracy.

### Text2Sign

English text → native SMPL-X motion (`smplx_params_v1`) for avatar playback. The current model
moves and renders reliably, but valid rendering is not evidence of linguistically correct signing.
Hand dynamics and semantic quality remain research gates.

## Status

| Surface | Status | What that means |
| --- | --- | --- |
| Hosted product | Research prototype | Authenticated workspace, hosted API, and MCP tools under active evaluation. |
| Hosted API | Alpha | Conservative limits. Preview metering is not billing. |
| Python SDK | Alpha `0.1.0a4` | Apache-2.0 client. Pin versions and handle typed errors. |
| Sign2Text | Experimental | Not reliable open-ended translation. Signer review remains required. |
| Text2Sign | Experimental | Native SMPL-X output; semantic and hand quality are not established. |
| Published research | Evidence with limits | Proxy metrics are not comprehension. |
| This repository | Public home | Links, contracts, SDK mirror, and examples. Not the model source. |

## Try the hosted API

The API is alpha and requires a key created after accepting the current Terms and Privacy
Notice. Create and revoke keys in the [developer dashboard](https://www.signify-ai.org/developers/api-keys).

```bash
export SIGNIFY_API_KEY="your-api-key"

curl -sS https://api.signify-ai.org/v1/translations/text-to-sign \
  -H "Authorization: Bearer $SIGNIFY_API_KEY" \
  -H "Signify-API-Version: 2026-08-09" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(python3 -c 'import uuid; print(uuid.uuid4())')" \
  -d '{"text":"Good morning"}'
```

The response contains native SMPL-X frames, `generation_id`, `pose_format`,
`pose_schema_version`, and duration metadata. Inspect `pose_schema_version` before assuming a
frame width.

Or use the Python SDK:

```bash
pip install --pre signify-ai
```

```python
from signify_ai import Signify

with Signify() as client:
    result = client.text_to_sign.generate(text="Good morning")
    print(result.generation_id, result.pose_format, result.duration_seconds)
```

Sign2Text accepts already-extracted pose frames, not video:

```python
translation = client.sign_to_text.translate(
    frames=frames,  # N x 383 Sign2Text V2 regional-landmark features
    fps=15.0,
    pose_format="sign2text_features_v2.schema.v2",
)
print(translation.status, translation.text, translation.quality_label)
```

The backend retains a 540-D `mediapipe540` compatibility path for earlier alpha clients. Prefer
the V2 schema for new integrations and check capability metadata at runtime.

Full setup, endpoint notes, and MCP configuration: [`docs/quickstart.md`](./docs/quickstart.md) and
the canonical [developer documentation](https://www.signify-ai.org/developers/docs).

## Research, with limits

We publish the work and the boundaries.

| Date | Program | Publication | Type |
| --- | --- | --- | --- |
| 2026-08-13 | Sign2Text | [What we learned before scaling Sign2Text](https://www.signify-ai.org/research/sign2text/what-we-learned-before-scaling) | Research note |
| 2026-08-12 | Text2Sign | [A working motion pipeline is not yet learned signing](https://www.signify-ai.org/research/text2sign/native-v4-output-quality) | Research note |
| 2026-07-20 | Text2Sign | [A valid render is not a valid sign](https://www.signify-ai.org/research/text2sign/smplx-reconstruction#negative-results) | Research note |
| 2026-07-18 | Text2Sign | [Video-native SMPL-X reconstruction for Ghanaian Sign Language](https://www.signify-ai.org/research/text2sign/smplx-reconstruction) | Technical report |

> **Evidence boundary.** Product plumbing, renderability, proxy metrics, and demonstrations are
> not evidence of unrestricted Ghanaian Sign Language accuracy. Strong language-quality claims
> require native or fluent signer review under the published evaluation contract.

Read the [research index](./research/README.md), the [machine-readable publication
metadata](./research/publications.json), and the canonical [research portal](https://www.signify-ai.org/research).

## What is in this repository

| Path | Contents |
| --- | --- |
| [`research/`](./research) | Published research index, evidence boundary, and publication metadata |
| [`contracts/`](./contracts) | Versioned OpenAPI, SDK release, and MCP manifests |
| [`sdks/python/`](./sdks/python) | Apache-2.0 Python client mirror, also published on PyPI |
| [`examples/`](./examples) | `curl`, Python, JavaScript, and MCP integration examples |
| [`docs/`](./docs) | Quickstart, API notes, and FAQ |
| [`assets/brand/`](./assets/brand) | Logo, wordmark, and brand imagery. Usage terms are in [`BRAND.md`](./BRAND.md). |
| [`scripts/`](./scripts) | Public-tree audit and contract consistency checks |

## Public boundary

This repository is the public face of Signify, not a mirror of the private monorepo. It does not
contain the hosted application, training code, model weights, datasets, or internal research
notes. The Python SDK source is mirrored because the client is Apache-2.0 and published on PyPI.

Nothing here grants a license to model weights, training data, the hosted service, or the Signify
trademarks. Hosted API use is governed by the [Terms of Service](https://www.signify-ai.org/terms).

## Security

Do not open a public issue for a suspected vulnerability. Use [GitHub private vulnerability
reporting](https://github.com/zahemen9900/signify-ai/security/advisories/new) and see
[`SECURITY.md`](./SECURITY.md). Never include API keys, raw pose data, or personal data in a report.

## Citation

If you use Signify's public materials, cite this repository or the specific research report you
rely on. Machine-readable metadata is in [`CITATION.cff`](./CITATION.cff).

## License

- Code, SDK, and examples: [Apache-2.0](./LICENSE)
- Documentation and research prose: [CC BY 4.0](./LICENSE-docs)
- Brand assets: all rights reserved; see [`BRAND.md`](./BRAND.md)

<div align="center">
  <img src="./assets/brand/signify-footer-ascii.svg" alt="" width="100%" />
</div>

<p align="center">
  <sub>Designed and engineered in Ghana. © 2026 Zahemen Technologies Inc.</sub>
</p>
