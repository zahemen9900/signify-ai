#!/usr/bin/env bash
set -euo pipefail

: "${SIGNIFY_API_KEY:?Set SIGNIFY_API_KEY to a key from https://www.signify-ai.org/developers/api-keys}"

API_VERSION="${SIGNIFY_API_VERSION:-2026-08-09}"
PAYLOAD="${1:-frames.json}"

if [[ ! -f "${PAYLOAD}" ]]; then
  echo "Usage: $0 frames.json" >&2
  echo "The file must contain {\"frames\": [[...383 values...]], \"fps\": 15.0}" >&2
  exit 1
fi

BODY="$(python3 - "${PAYLOAD}" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8") as handle:
    document = json.load(handle)

frames = document.get("frames")
if not isinstance(frames, list) or not frames:
    raise SystemExit("frames must be a non-empty list")

print(json.dumps({
    "frames": frames,
    "fps": float(document.get("fps", 15.0)),
    "pose_format": document.get("pose_format", "sign2text_features_v2.schema.v2"),
}))
PY
)"

IDEMPOTENCY_KEY="$(python3 -c 'import uuid; print(uuid.uuid4())')"

curl -sS https://api.signify-ai.org/v1/translations/sign-to-text \
  -H "Authorization: Bearer ${SIGNIFY_API_KEY}" \
  -H "Signify-API-Version: ${API_VERSION}" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: ${IDEMPOTENCY_KEY}" \
  -d "${BODY}"
