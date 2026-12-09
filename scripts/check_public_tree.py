#!/usr/bin/env python3
"""Audit the public repository tree before publishing.

This is a leak-prevention and consistency check, not a general-purpose linter. It fails on
private-repository references, credentials, internal hostnames, broken relative links, oversized
files, and versioned-contract drift.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]

EXCLUDED_DIRS = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "venv",
}

TEXT_SUFFIXES = {
    "",
    ".cff",
    ".css",
    ".csv",
    ".editorconfig",
    ".gitattributes",
    ".gitignore",
    ".html",
    ".js",
    ".json",
    ".md",
    ".mjs",
    ".py",
    ".sh",
    ".svg",
    ".toml",
    ".tsv",
    ".txt",
    ".typed",
    ".yaml",
    ".yml",
}

EMPTY_FILES_ALLOWED = {"py.typed"}

ALLOWED_BINARY_SUFFIXES = {".gif", ".ico", ".jpeg", ".jpg", ".png", ".webp"}

FORBIDDEN_SUFFIXES = {
    ".avi",
    ".ckpt",
    ".db",
    ".gz",
    ".joblib",
    ".key",
    ".mkv",
    ".mov",
    ".mp3",
    ".mp4",
    ".npy",
    ".npz",
    ".onnx",
    ".p12",
    ".pem",
    ".pfx",
    ".pkl",
    ".pt",
    ".pth",
    ".rar",
    ".safetensors",
    ".sqlite",
    ".tar",
    ".wav",
    ".zip",
    ".7z",
}

# Project-specific identifiers are checked by the private publishing workflow. This public
# audit intentionally contains only generic leak patterns, so the file itself reveals nothing
# about private repository names or infrastructure.
FORBIDDEN_PATTERNS = [
    ("personal email address", re.compile(
        r"[A-Za-z0-9._%+-]+@(?:gmail|googlemail|yahoo|outlook|hotmail|protonmail)\.com",
        re.IGNORECASE,
    )),
    ("absolute POSIX home path", re.compile(r"/home/[A-Za-z0-9._-]+/")),
    ("absolute macOS home path", re.compile(r"/Users/[A-Za-z0-9._-]+/")),
    ("absolute Windows home path", re.compile(r"[A-Za-z]:\\Users\\", re.IGNORECASE)),
    ("Cloudflare preview hostname", re.compile(r"\.workers\.dev", re.IGNORECASE)),
    ("Cloud Run hostname", re.compile(r"\.run\.app", re.IGNORECASE)),
    ("Grafana hostname", re.compile(r"grafana\.", re.IGNORECASE)),
    ("Weights & Biases hostname", re.compile(r"wandb\.(?:ai|com)", re.IGNORECASE)),
    ("Neon hostname", re.compile(r"neon\.tech", re.IGNORECASE)),
    ("Vercel preview hostname", re.compile(r"vercel\.app", re.IGNORECASE)),
    ("private key material", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("cloud access key id", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("GitHub classic token", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("GitHub fine-grained token", re.compile(r"github_pat_[A-Za-z0-9_]{20,}")),
    ("Stripe secret key", re.compile(r"sk_(?:live|test)_[A-Za-z0-9]{12,}")),
    ("literal bearer token", re.compile(r"Bearer\s+[A-Za-z0-9._-]{25,}")),
]

MARKDOWN_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HTML_LINK = re.compile(r"(?:href|src)=\"([^\"]+)\"")

MAX_TEXT_BYTES = 1_000_000
MAX_ASSET_BYTES = 6_000_000

failures: list[str] = []
counts = {"files": 0, "text": 0, "json": 0, "links": 0, "assets": 0}


def fail(message: str) -> None:
    failures.append(message)


def is_excluded(path: Path) -> bool:
    return any(part in EXCLUDED_DIRS for part in path.relative_to(ROOT).parts)


def is_forbidden_name(path: Path) -> bool:
    name = path.name
    if name == ".env.example":
        return False
    if name == ".env" or name.startswith(".env."):
        return True
    return path.suffix.lower() in FORBIDDEN_SUFFIXES


def audit_text(path: Path, text: str) -> None:
    for label, pattern in FORBIDDEN_PATTERNS:
        match = pattern.search(text)
        if match:
            line = text.count("\n", 0, match.start()) + 1
            fail(f"{path.relative_to(ROOT)}:{line}: forbidden {label}: {match.group(0)!r}")


def audit_relative_links(path: Path, text: str) -> None:
    targets = MARKDOWN_LINK.findall(text) + HTML_LINK.findall(text)
    for target in targets:
        target = target.strip()
        if not target or target.startswith(("#", "http://", "https://", "mailto:", "tel:", "data:")):
            continue
        if target.startswith("/") or "{{" in target or "<" in target:
            continue
        clean = urlsplit(target).path
        if not clean:
            continue
        counts["links"] += 1
        resolved = (path.parent / clean).resolve()
        if not resolved.exists():
            fail(f"{path.relative_to(ROOT)}: broken relative link: {target}")


def audit_json(path: Path, text: str) -> None:
    counts["json"] += 1
    try:
        document = json.loads(text)
    except json.JSONDecodeError as exc:
        fail(f"{path.relative_to(ROOT)}: invalid JSON: {exc}")
        return

    relative = path.relative_to(ROOT).as_posix()

    if relative == "research/publications.json":
        if document.get("canonicalUrl") != "https://www.signify-ai.org/research":
            fail("research/publications.json: canonicalUrl must point at the research portal")
        publications = document.get("publications")
        if not isinstance(publications, list) or not publications:
            fail("research/publications.json: publications must be a non-empty list")
            return
        for publication in publications:
            if not isinstance(publication, dict):
                fail("research/publications.json: every publication must be an object")
                continue
            slug = publication.get("slug", "")
            if not re.fullmatch(r"[a-z0-9-]+", str(slug)):
                fail(f"research/publications.json: invalid slug {slug!r}")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(publication.get("date", ""))):
                fail(f"research/publications.json: invalid date for {slug!r}")
            if publication.get("program") not in {"sign2text", "text2sign"}:
                fail(f"research/publications.json: invalid program for {slug!r}")
            if not str(publication.get("url", "")).startswith("https://www.signify-ai.org/research/"):
                fail(f"research/publications.json: invalid url for {slug!r}")

    if relative == "contracts/signify-public-api-2026-08-09.json":
        if not str(document.get("openapi", "")).startswith("3."):
            fail("API contract: expected OpenAPI 3.x")
        if document.get("info", {}).get("version") != "2026-08-09":
            fail("API contract: info.version must be 2026-08-09")
        if document.get("servers") != [{"url": "https://api.signify-ai.org"}]:
            fail("API contract: servers must be the hosted API")
        scheme = document.get("components", {}).get("securitySchemes", {}).get("SignifyApiKey", {})
        if scheme.get("scheme") != "bearer":
            fail("API contract: SignifyApiKey must use bearer authentication")

    if relative == "contracts/signify-sdk-release.json":
        if document.get("packageName") != "signify-ai":
            fail("SDK release: packageName must be signify-ai")
        if document.get("license") != "Apache-2.0":
            fail("SDK release: license must be Apache-2.0")
        changelog = str(document.get("changelogUrl", ""))
        if not changelog.startswith("https://github.com/zahemen9900/signify-ai/"):
            fail("SDK release: changelogUrl must point at the public repository")

    if relative == "contracts/signify-mcp-release.json":
        if document.get("endpoint") != "https://api.signify-ai.org/mcp":
            fail("MCP release: unexpected endpoint")
        if document.get("transport") != "Streamable HTTP":
            fail("MCP release: unexpected transport")

    if relative == "examples/mcp/signify.mcp.json":
        if document.get("url") != "https://api.signify-ai.org/mcp":
            fail("MCP example: unexpected endpoint")


def main() -> int:
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or is_excluded(path):
            continue

        counts["files"] += 1
        size = path.stat().st_size
        suffix = path.suffix.lower()

        if is_forbidden_name(path):
            fail(f"{path.relative_to(ROOT)}: forbidden file type or name")
            continue

        if suffix in ALLOWED_BINARY_SUFFIXES:
            counts["assets"] += 1
            if size > MAX_ASSET_BYTES:
                fail(f"{path.relative_to(ROOT)}: asset exceeds {MAX_ASSET_BYTES} bytes")
            continue

        if suffix not in TEXT_SUFFIXES:
            fail(f"{path.relative_to(ROOT)}: unexpected file type {suffix!r}")
            continue

        counts["text"] += 1
        if size > MAX_TEXT_BYTES:
            fail(f"{path.relative_to(ROOT)}: text file exceeds {MAX_TEXT_BYTES} bytes")
            continue

        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            fail(f"{path.relative_to(ROOT)}: text file is not valid UTF-8")
            continue

        if not text.strip() and path.name not in EMPTY_FILES_ALLOWED:
            fail(f"{path.relative_to(ROOT)}: empty file")

        if path.name == "check_public_tree.py":
            # The audit file necessarily contains the detection patterns themselves.
            continue

        audit_text(path, text)
        audit_relative_links(path, text)
        if suffix == ".json":
            audit_json(path, text)

    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    if "Apache License" not in license_text:
        fail("LICENSE: expected Apache License 2.0 text")

    docs_license = (ROOT / "LICENSE-docs").read_text(encoding="utf-8")
    if "Attribution 4.0 International" not in docs_license:
        fail("LICENSE-docs: expected CC BY 4.0 text")

    if failures:
        print("Public tree audit failed:\n", file=sys.stderr)
        for failure in failures:
            print(f"  - {failure}", file=sys.stderr)
        return 1

    print("Public tree audit passed")
    print(
        "  files={files} text={text} json={json} relative_links={links} assets={assets}".format(
            **counts
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
