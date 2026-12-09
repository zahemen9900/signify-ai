from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from signify_ai import Signify, SignifyError

FRAME_WIDTH = 383


def load_frames(path: Path) -> tuple[list[list[float]], float]:
    if not path.exists():
        print(
            f"{path} not found; using shape-only zero frames. "
            "The output is not a meaningful translation.",
            file=sys.stderr,
        )
        return [[0.0] * FRAME_WIDTH for _ in range(2)], 15.0

    document = json.loads(path.read_text(encoding="utf-8"))
    frames = document.get("frames")
    if not isinstance(frames, list) or not frames:
        raise SystemExit("frames must be a non-empty list")

    for index, frame in enumerate(frames):
        if not isinstance(frame, list) or len(frame) != FRAME_WIDTH:
            raise SystemExit(f"frame {index} must contain {FRAME_WIDTH} values")

    return frames, float(document.get("fps", 15.0))


def main() -> None:
    if not os.getenv("SIGNIFY_API_KEY"):
        raise SystemExit(
            "Set SIGNIFY_API_KEY to a key from https://www.signify-ai.org/developers/api-keys"
        )

    path = Path(sys.argv[1] if len(sys.argv) > 1 else "frames.json")
    frames, fps = load_frames(path)

    with Signify() as client:
        result = client.sign_to_text.translate(
            frames=frames,
            fps=fps,
            pose_format="sign2text_features_v2.schema.v2",
        )
        print("status:", result.status)
        print("text:", result.text)
        print("quality_label:", result.quality_label)
        print("failure_reason:", result.failure_reason)
        print("confidence:", result.confidence)
        print("confidence_semantics:", result.confidence_semantics)
        print("calibrated_probability:", result.calibrated_probability)
        print("alternatives:", result.alternatives)
        print("request_id:", result.request.request_id)
        print("model_version:", result.request.model_version)


if __name__ == "__main__":
    try:
        main()
    except SignifyError as exc:
        raise SystemExit(f"{exc.code}: {exc.message} (request_id={exc.request_id})") from exc
