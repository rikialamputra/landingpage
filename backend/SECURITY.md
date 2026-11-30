# Security Notes

- Phase 1 exposes only a job-recording API; no remote commands are executed.
- Generate API_TOKEN using a cryptographically secure random generator (e.g. `openssl rand -hex 32`).
- Keep API reachable only on localhost/internal network and behind HTTPS reverse proxy.
- Do not commit `.env`, credentials, SSH keys, or customer secrets.
- Next phase will add reviewed allowlisted operations, SSH host-key pinning, dedicated restricted accounts, per-target access controls, and audit trails before any execution.
