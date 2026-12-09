# Contributing

Thanks for helping improve Signify's public surfaces. This repository covers the SDK, examples,
contracts, documentation, and research index. It is not the private model monorepo.

## What we accept

- Bug reports and fixes for the Python SDK, examples, contracts, and documentation.
- Improvements to accessibility, clarity, and link accuracy.
- Corrections to versioned contracts or release metadata that have drifted from the hosted service.
- New small examples that use only the public API and contain no private data.

## What we do not accept

- Model, training, dataset, checkpoint, or inference-server contributions.
- Changes to published research claims, evidence tiers, or artifact clearance.
- Brand asset restyling or new trademarks.
- Code or data copied from the private monorepo.
- Secrets, API keys, personal data, raw pose sequences, or licensed model payloads.

Research corrections belong on the canonical [research portal](https://www.signify-ai.org/research).
Open an issue if a public link or summary is stale.

## Development

Requirements: Python 3.10–3.14 for the SDK, plus `curl` and optionally Node 18+ for the examples.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e "sdks/python[dev]"
```

Run the public-tree audit from the repository root:

```bash
python scripts/check_public_tree.py
python sdks/python/scripts/check_contract.py
```

Run the SDK checks from `sdks/python`:

```bash
pytest
ruff check .
mypy
```

## Pull requests

- Keep changes scoped to one concern.
- Do not include secrets, private paths, internal hostnames, or personal contact details.
- Confirm every relative link and external link resolves.
- Do not add a language-quality claim that is not supported by a published report.
- By contributing, you agree that code contributions are licensed under Apache-2.0 and
  documentation contributions under CC BY 4.0, as described in [`LICENSE`](./LICENSE) and
  [`LICENSE-docs`](./LICENSE-docs).

## Security

Do not open a public issue for a suspected vulnerability. See [`SECURITY.md`](./SECURITY.md).

## Conduct

Participation is governed by [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md).
