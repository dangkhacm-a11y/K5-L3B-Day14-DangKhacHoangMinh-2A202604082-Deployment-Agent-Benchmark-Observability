# Day 14 Deployment

## Platform

- Platform: Render Blueprint
- Blueprint file path: `06-lab-complete/render.yaml`
- Web service root: `06-lab-complete/`
- Redis: Render Key Value service declared by the Blueprint
- Public URL: `https://k5-l3b-day14-dangkhachoangminh.onrender.com`

## Environment variables

Configured by the Blueprint / Render Dashboard:

- `AGENT_API_KEY`: set as a secret in Render; do not write its value here or commit it.
- `REDIS_URL`: supplied from the Render Key Value connection string.
- `RATE_LIMIT_PER_MINUTE`: `10`.
- `DAILY_BUDGET_USD`: `1.0`.
- `PORT`: supplied by Render and consumed by the Dockerfile command.
- `ENVIRONMENT`: the application code defaults this to `development` when not explicitly set; set it to `staging` in Render if desired.

## Verification

CP6 public URL and observed HTTP codes:

| Request | Expected | Observed |
|---|---:|---:|
| `GET /health` | 200 | 200 |
| `GET /ready` | 200 | 503 initially; 200 after Redis configuration |
| `POST /ask` without API key | 401 | 401 |
| `POST /ask` with API key | 200 | 200 |

Screenshots: add `dashboard.png`, `running.png`, and `test.png` under `screenshots/` after deployment and verification.
