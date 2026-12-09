import { randomUUID } from "node:crypto";

const apiKey = process.env.SIGNIFY_API_KEY;
if (!apiKey) {
  console.error(
    "Set SIGNIFY_API_KEY to a key from https://www.signify-ai.org/developers/api-keys",
  );
  process.exit(1);
}

const text = process.argv[2] ?? "Good morning";
const apiVersion = process.env.SIGNIFY_API_VERSION ?? "2026-08-09";

const response = await fetch("https://api.signify-ai.org/v1/translations/text-to-sign", {
  method: "POST",
  headers: {
    Authorization: `Bearer ${apiKey}`,
    "Signify-API-Version": apiVersion,
    "Content-Type": "application/json",
    "Idempotency-Key": randomUUID(),
  },
  body: JSON.stringify({ text }),
});

if (!response.ok) {
  const detail = await response.text();
  console.error(`Signify API error ${response.status}: ${detail.slice(0, 2000)}`);
  process.exit(1);
}

const result = await response.json();
console.log({
  generation_id: result.generation_id,
  pose_format: result.pose_format,
  pose_schema_version: result.pose_schema_version,
  frames: Array.isArray(result.poses) ? result.poses.length : undefined,
  duration_seconds: result.duration_seconds,
});
