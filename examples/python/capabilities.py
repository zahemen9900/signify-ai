from __future__ import annotations

import json
import os

from signify_ai import Signify, SignifyError


def main() -> None:
    if not os.getenv("SIGNIFY_API_KEY"):
        raise SystemExit(
            "Set SIGNIFY_API_KEY to a key from https://www.signify-ai.org/developers/api-keys"
        )

    with Signify() as client:
        capabilities = client.capabilities.retrieve()
        print("api_version:", capabilities.api_version)
        print("data_use_policy:", json.dumps(dict(capabilities.data_use_policy), indent=2))

        for capability in capabilities.capabilities:
            print()
            print("name:", capability.name)
            print("available:", capability.available)
            print("model_version:", capability.model_version)
            print("pose_formats:", ", ".join(capability.pose_formats))
            print("maturity:", capability.maturity)


if __name__ == "__main__":
    try:
        main()
    except SignifyError as exc:
        raise SystemExit(f"{exc.code}: {exc.message} (request_id={exc.request_id})") from exc
