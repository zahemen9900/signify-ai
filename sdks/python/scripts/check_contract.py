from __future__ import annotations

import json
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
SDK_SRC = REPOSITORY_ROOT / "sdks" / "python" / "src"
RELEASE = json.loads(
    (REPOSITORY_ROOT / "contracts" / "signify-sdk-release.json").read_text(encoding="utf-8")
)
CONTRACT = REPOSITORY_ROOT / "contracts" / f"signify-public-api-{RELEASE['apiVersion']}.json"
EXPECTED_PATHS = {
    "/v1/capabilities",
    "/v1/text-to-sign/generations",
    "/v1/sign-to-text/translations",
    "/v1/translations/text-to-sign",
    "/v1/translations/sign-to-text",
    "/v1/models/active",
    "/v1/jobs/{job_id}",
    "/v1/usage/summary",
    "/v1/usage/events",
    "/v1/usage/estimates",
}


def main() -> None:
    sys.path.insert(0, str(SDK_SRC))
    from signify_ai._client import DEFAULT_API_VERSION, DEFAULT_BASE_URL

    document = json.loads(CONTRACT.read_text(encoding="utf-8"))
    assert document["info"]["version"] == DEFAULT_API_VERSION
    assert document["info"]["version"] == RELEASE["apiVersion"]
    assert document["servers"] == [{"url": DEFAULT_BASE_URL}]
    assert document["servers"] == [{"url": RELEASE["baseUrl"]}]
    assert set(document["paths"]) == EXPECTED_PATHS
    assert document["components"]["securitySchemes"]["SignifyApiKey"]["scheme"] == "bearer"
    for path in EXPECTED_PATHS:
        for operation in document["paths"][path].values():
            assert operation["security"] == [{"SignifyApiKey": []}]


if __name__ == "__main__":
    main()
