# Security policy

## Supported surfaces

| Surface | Current version |
| --- | --- |
| Hosted API contract | `2026-08-09` |
| Python SDK | `0.1.0a4` |
| Hosted MCP | `signify-mcp-v1` |

The hosted API and SDK are alpha. Security fixes are applied to the current public version; older
alpha versions may not receive patches.

## Report a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/zahemen9900/signify-ai/security/advisories/new).
Do not open a public issue for a suspected vulnerability.

Include, where possible:

- the affected endpoint, package, or example;
- the version and API contract version;
- the request ID from a failed call;
- a minimal reproduction and the observed impact;
- whether the issue affects authentication, tenant isolation, scope enforcement, credential
  handling, or data exposure.

Never include an API key, raw pose data, personal data, or other sensitive payloads in a report. If
a secret may have been exposed, revoke it first, then report the exposure.

## Scope

In scope:

- hosted API authentication, authorization, tenant isolation, and scope enforcement;
- SDK handling of credentials, retries, streaming, and typed errors;
- public contracts, examples, and documentation that could cause insecure integrations;
- MCP authentication, scope enforcement, and request handling.

Out of scope:

- model accuracy, linguistic quality, or research claims (these are research questions, not
  security vulnerabilities);
- vulnerabilities in third-party dependencies (report them upstream, then tell us if Signify users
  are affected);
- denial-of-service, volumetric attacks, or resource exhaustion;
- social engineering, physical access, or issues requiring a compromised device;
- reports that only demonstrate missing hardening headers without a concrete impact.

## What to expect

We review reports through the GitHub advisory thread and may ask for a minimal reproduction. We do
not operate a paid bug bounty.

## Good-faith research

We support good-faith security research and will review reports in that spirit. Please avoid
privacy violations, service disruption, data exfiltration, and access to data that is not yours. If
you are unsure whether a test is safe, ask first through the advisory thread.
