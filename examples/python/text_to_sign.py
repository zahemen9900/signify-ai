from __future__ import annotations

import os

from signify_ai import Signify, SignifyError


def main() -> None:
    if not os.getenv("SIGNIFY_API_KEY"):
        raise SystemExit(
            "Set SIGNIFY_API_KEY to a key from https://www.signify-ai.org/developers/api-keys"
        )

    with Signify() as client:
        result = client.text_to_sign.generate(text="Good morning")
        print("generation_id:", result.generation_id)
        print("pose_format:", result.pose_format)
        print("pose_schema_version:", result.pose_schema_version)
        print("frames:", len(result.poses))
        print("duration_seconds:", result.duration_seconds)
        print("request_id:", result.request.request_id)
        print("model_version:", result.request.model_version)


if __name__ == "__main__":
    try:
        main()
    except SignifyError as exc:
        raise SystemExit(f"{exc.code}: {exc.message} (request_id={exc.request_id})") from exc
