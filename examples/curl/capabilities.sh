#!/usr/bin/env bash
set -euo pipefail

: "${SIGNIFY_API_KEY:?Set SIGNIFY_API_KEY to a key from https://www.signify-ai.org/developers/api-keys}"

API_VERSION="${SIGNIFY_API_VERSION:-2026-08-09}"

curl -sS https://api.signify-ai.org/v1/capabilities \
  -H "Authorization: Bearer ${SIGNIFY_API_KEY}" \
  -H "Signify-API-Version: ${API_VERSION}"

printf '\n'

curl -sS https://api.signify-ai.org/v1/models/active \
  -H "Authorization: Bearer ${SIGNIFY_API_KEY}" \
  -H "Signify-API-Version: ${API_VERSION}"
