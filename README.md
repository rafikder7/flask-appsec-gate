# flask-appsec-gate

Small lab showing app security checks on a pull request, plus basic CI supply-chain hardening.

This repo covers two things: common app bugs (secrets, SQL injection, weak container/nginx setup) and a safer GitHub Actions setup after the Trivy GitHub Action compromise (CVE-2026-33634, March 2026). The workflow uses full commit SHAs instead of movable tags, `persist-credentials: false` on checkout, least-privilege permissions, and Dependabot to keep pinned actions updated.

## Scanners (4, free)
- Betterleaks: scans the working tree for secrets.
- CodeQL: Python static analysis.
- Trivy: checks dependencies and the built image for HIGH/CRITICAL issues.
- ZAP by Checkmarx: baseline DAST scan against the running app.

## Demo flaws (before -> after)
1. Fake hardcoded API key in `app/app.py` -> read `API_KEY` from environment (`.env.example` included, `.env` ignored).
2. SQL query built with string formatting in `/user?name=` -> parameterized SQLite query (`?`).
3. Outdated `requests` version, container running as root, missing Nginx security headers -> upgraded dependency, non-root container user, Nginx security headers (`server_tokens off`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Content-Security-Policy`).

## GitHub results note
On the vulnerable PR, `CodeQL (SAST)` can show green because the analysis/upload job finished, while `Code scanning results / CodeQL` shows red because CodeQL found the SQL injection alert. That is normal GitHub behavior.

## Screenshots
- Red PR (checks failing): <!-- add screenshot link -->
- CodeQL inline alert: <!-- add screenshot link -->
- Green PR (checks passing): <!-- add screenshot link -->

## Run locally
```bash
cp .env.example .env
docker compose up -d --build
curl http://localhost:8080/health
curl "http://localhost:8080/user?name=alice"
curl -I http://localhost:8080/health
docker compose down -v
```

## Notes
- Betterleaks runs as `betterleaks fs $(git ls-files)` on tracked PR files, so fixing the secret in a new commit is enough. Scanning `.git` history or old commits would still find the old leaked demo key.
- The leaked key used in the Red demo is fake/synthetic.
- Actions are pinned to full commit SHAs and the Trivy action is on a patched release (not a compromised pre-incident tag range).
- ZAP baseline ignores rule 10035 (HSTS) for this local HTTP demo only. HSTS is not appropriate on plain `http://localhost`; in real HTTPS deployments it should be enabled.
