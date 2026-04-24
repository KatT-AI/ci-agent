# Security Policy

## Reporting a vulnerability

If you discover a security vulnerability in CI Agent, **please do not open a public issue**. Instead, report it privately to:

**kateryna.turuntseva@plantwisdom.ai**

You will receive an acknowledgement within 72 hours and a fix target within 14 days for confirmed issues.

## In scope

- Authentication bypass (API key, OAuth, SharePoint auth)
- Data leakage (CI projects, vendor documents, SharePoint exports)
- Injection — SQL, command, or prompt injection
- Audit-trail tampering (GMP-critical — 21 CFR Part 211 / ICH Q10)
- Unauthorized PDCA phase transitions
- Bypass of task cancel-vs-delete policy (no physical deletion allowed)

## Out of scope

- Issues requiring tenant-admin access
- DoS via unbounded generation requests (rate limiting is a deployment concern)
- Vulnerabilities in third-party dependencies — please report those upstream
- Findings that require physical access to the Azure tenant

## Supported versions

Only the `main` branch is actively maintained. Security fixes are not back-ported.

## Disclosure

Coordinated disclosure is appreciated. Public write-ups are welcome once a fix is deployed; credit will be given in the release notes.
