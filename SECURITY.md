# Security policy

This project is early-stage software, not a certified or fully audited enterprise gateway. Use the latest released version and review the changelog; no formal support window or response SLA is promised.

## Report privately

Do not publish exploitable vulnerabilities, secrets or customer data in a public issue. If private vulnerability reporting is enabled, use the repository's Security tab. Otherwise contact OGC NewFinity privately through [our website](https://ogcnewfinity.com/), requesting a secure reporting channel before sending sensitive details.

Include the affected version, impact and safe reproduction steps. Please allow reasonable time for investigation before public disclosure. Reports are reviewed on a best-effort basis.

## Safe deployment

Keep the gateway on a trusted network; the default Compose binding is loopback. Configure ROUTER_API_KEY before remote access, use TLS and firewall/rate-limit controls, protect provider credentials and never commit dotenv files. The shared API key protects only chat; it does not provide tenant isolation or replace a production identity system. See [deployment guidance](docs/CONFIGURATION.md).
