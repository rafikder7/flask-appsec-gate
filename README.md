# flask-appsec-gate

Small lab to show security checks catching real issues in a pull request, then passing after fixes.

## What this is
- Flask API + SQLite behind Nginx, running with Docker Compose.
- GitHub Actions workflow runs 4 scanners on pull requests.
- Demo flow: vulnerable PR (Red) -> fixes (Green).

## Scanners
- Betterleaks: scans for leaked secrets in the working tree (`betterleaks fs .`).
- CodeQL: Python SAST.
- Trivy: scans dependencies and the built container image for HIGH/CRITICAL issues.
- ZAP by Checkmarx: baseline DAST scan against the running app.

## Intentional flaws (demo)
1. Fake hardcoded API key in `app/app.py` -> caught by Betterleaks. Fix: read `API_KEY` from environment (`.env.example` provided, `.env` ignored).
2. SQL query built with string formatting in `/user?name=` -> caught by CodeQL. Fix: parameterized SQLite query.
3. Outdated `requests` version, container running as root, and missing Nginx security headers -> caught by Trivy / ZAP by Checkmarx. Fix: upgrade dependency, run as non-root, add basic security headers.

## Why actions are SHA-pinned
GitHub Actions in `.github/workflows/appsec.yml` are pinned to full commit SHAs (not floating tags). Docker base images are pinned by digest. This reduces supply-chain risk if a tag is moved. Example: the Trivy GitHub Action tag compromise (CVE-2026-33634, March 2026) showed why mutable tags should not be trusted blindly.

## Run locally
```bash
cp .env.example .env
docker compose up --build
curl http://localhost:8080/health
curl "http://localhost:8080/user?name=alice"
```

## Screenshots
- Red (PR with flaws): <!-- add screenshot -->
- Green (after fixes): <!-- add screenshot -->

## Notes
- Betterleaks is run on the working tree for PR checks. If you scan full git history, an old leaked secret can still fail later commits; rewriting history is the clean fix in that case.
- This repo is for learning. The "secret" in the Red demo is fake/synthetic.
