# FAQ

## What is Signify?

Signify is a Ghana-first accessibility platform and active research prototype exploring
communication between Ghanaian Sign Language, English text, and expressive digital motion. It has
two experimental directions: Sign2Text (pose frames to English text) and Text2Sign (English text to
native SMPL-X motion).

## Is the product production-ready?

No. The product, hosted API, and models are under active evaluation. The application platform is
more mature than the demonstrated language quality of either model. Do not present model output as
a certified interpretation or as proof of comprehension. See the [research index](../research/README.md).

## What is in this repository?

Canonical links, a published-research index, versioned API/SDK/MCP contracts, the Apache-2.0 Python
SDK client, and small integration examples. It is the public face of Signify, not a mirror of the
private monorepo.

## What is not in this repository?

The hosted application, training code, model weights, datasets, internal research notes, deployment
configuration, and credentials. Nothing here grants a license to those assets.

## Why is the Python SDK source here?

The client is Apache-2.0 and published on [PyPI](https://pypi.org/project/signify-ai/). Mirroring the
source makes the public contract inspectable and gives examples a stable home. The hosted service
and models remain separate.

## How do I get an API key?

Sign in at [signify-ai.org](https://www.signify-ai.org), accept the current Terms and Privacy
Notice, then create a scoped key in the [developer dashboard](https://www.signify-ai.org/developers/api-keys).
The secret is shown once. Store it in a secret manager and revoke it when it is no longer needed.

## Why did my Sign2Text request return no text?

`status`, `quality_label`, `failure_reason`, and `alternatives` are part of the result. The system
may abstain when the pose input is unsupported, too short, or outside the evaluated distribution.
A confidence value is a model-similarity proxy, not calibrated accuracy. Use the abstention
metadata rather than forcing a translation.

## Can I use the sampled dataset?

The [signtalk-gh-sampled](https://huggingface.co/datasets/zahemen9900/signtalk-gh-sampled) dataset is
publicly listed, but it is derived from SignTalk-GH and the GSL Dictionary. The source corpora
retain their own licenses. Read the dataset card and clear the source terms before use.

## How do I report a bug or a security issue?

- Bugs in the SDK, examples, docs, or contracts: open a GitHub issue with the SDK version, API
  version, and a minimal reproduction. Never include an API key or raw sensitive payload.
- Security issues: use [GitHub private vulnerability reporting](https://github.com/zahemen9900/signify-ai/security/advisories/new).
  Do not open a public exploit issue. See [`SECURITY.md`](../SECURITY.md).
- Product, research, partnership, or accessibility questions: use the [contact
  page](https://www.signify-ai.org/contact).

## How do I cite Signify?

Cite the specific research report you rely on, or the repository as a whole. Machine-readable
metadata is in [`CITATION.cff`](../CITATION.cff).

## Why do links point to signify-ai.org?

The website is the canonical product and research surface. This repository is the stable public
home for references, contracts, and integration examples. When a report is corrected, the canonical
site changes first and this index follows.

## Does Signify have an official MCP server?

Yes, in hosted beta: `https://api.signify-ai.org/mcp`. It uses Streamable HTTP with a stateless
per-request core and manual bearer authentication. OAuth discovery and dynamic client registration
are not implemented. See [`examples/mcp`](../examples/mcp).
