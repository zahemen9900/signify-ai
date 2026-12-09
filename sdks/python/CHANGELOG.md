# Changelog

## 0.1.0a4 — 2026-12-06

- Default `translate_sign_to_text` to the canonical Sign2Text V2 `383-D`
  `sign2text_features_v2.schema.v2` wire contract (while backend preserves
  backward-compatible ingress adaptation for `0.1.0a2`/`0.1.0a3` `540-D`
  `mediapipe540` clients).
- Use the canonical `/v1/translations/*` routes while retaining server-side
  compatibility aliases for earlier alpha paths.
- Parse explicit Sign2Text abstention, alternatives, quality, failure reason,
  and model-proxy score semantics.
- Expose capability maturity without interpreting availability as accuracy.

## 0.1.0a3 — 2026-08-09

- Add exact Decimal compute usage, summaries, events and operation estimates.
- Adopt the additive `2026-08-09` API contract and `cu-preview-v0` metadata.
- Remove the unused pre-release wall-clock `billable_compute_units` field.
- Keep compute enforcement and monetary billing disabled.

## 0.1.0a2 — 2026-08-08

- Preserve the immutable `0.1.0a1` baseline while advancing the release candidate.
- Harden retries, async streaming cleanup, artifact inspection, and release provenance.
- Add the durable Signify project/environment binding expected by the commercial API.

## 0.1.0a1 — 2026-08-07

- Initial experimental sync and async clients.
- Text-to-sign generation and NDJSON streaming.
- Sign-to-text translation and capability discovery.
- Typed responses, structured errors, safe retries, request IDs, and optional NumPy conversion.
