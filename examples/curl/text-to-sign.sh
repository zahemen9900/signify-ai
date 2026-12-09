#!/usr/bin/env bash
set -euo pipefail

: "${SIGNIFY_API_KEY:?Set SIGNIFY_API_KEY to a key from https://www.signify-ai.org/developers/api-keys}"

API_VERSION="${SIGNIFY_API_VERSION:-2026-08-09}"
TEXT="${1:-Good morning}"

BODY="$(python3 -c 'import json, sys; print(json.dumps({"text": sys.argv[1]}))' "${TEXT}")"
IDEMPOTENCY_KEY="$(python3 -c 'import uuid; print(uuid.uuid4())')"

# The response contains the full SMPL-X pose sequence and can be large.
curl -sS https://api.signify-ai.org/v1/translations/text-to-sign \
  -H "Authorization: Bearer ${SIGNIFY_API_KEY}" \
  -H "Signify-API-Version: ${API_VERSION}" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: ${IDEMPOTENCY_KEY}" \
  -d "${BODY}"
