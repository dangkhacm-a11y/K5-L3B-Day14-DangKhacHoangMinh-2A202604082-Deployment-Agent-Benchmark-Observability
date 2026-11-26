# Day 14 Deployment

## Platform

- Platform: Render Blueprint
- Blueprint file path: `06-lab-complete/render.yaml`
- Web service root: `06-lab-complete/`
- Redis: Render Key Value service declared by the Blueprint
- Public URL: _Fill in after deployment._

## Environment variables

Configured by the Blueprint / Render Dashboard:

- `AGENT_API_KEY`: set as a secret in Render; do not write its value here or commit it.
- `REDIS_URL`: supplied from the Render Key Value connection string.
- `RATE_LIMIT_PER_MINUTE`: `10`.
- `DAILY_BUDGET_USD`: `1.0`.
- `PORT`: supplied by Render and consumed by the Dockerfile command.
- `ENVIRONMENT`: defaults to `staging` in the application when not explicitly set.

## Verification

Fill in the public URL and actual HTTP codes after running the CP6 checks in `CHECKPOINTS.md`:

| Request | Expected | Observed |
|---|---:|---:|
| `GET /health` | 200 | _Pending deployment_ |
| `GET /ready` | 200 | _Pending deployment_ |
| `POST /ask` without API key | 401 | _Pending deployment_ |
| `POST /ask` with API key | 200 | _Pending deployment_ |

Screenshots: add `dashboard.png`, `running.png`, and `test.png` under `screenshots/` after deployment and verification.
