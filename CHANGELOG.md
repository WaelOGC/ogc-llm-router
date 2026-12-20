# Changelog

## Unreleased — proposed v0.2.0

- Unified OGC NewFinity branding, API and configuration documentation, contribution/security policies and optional commercial service information.
- Optional bearer authentication for chat. Compose now binds to loopback by default; remote deployments must explicitly configure safe ingress.
- Model-specific cost estimates with optional overrides; unknown model estimates now return null.
- Non-transport unexpected failures no longer retry the same provider.
- Automated unit tests and non-publishing Docker build checks.

No release or Docker publication is implied by this entry.

## v0.1.0

- Initial multi-provider gateway, fallback, retries, latency and estimated cost telemetry.
- Docker/Compose setup.
