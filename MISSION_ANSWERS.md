# Day 14 Lab — Mission Answers

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found in `01-localhost-vs-production/develop/app.py`

1. **Hardcoded secrets and credentials:** `OPENAI_API_KEY` and `DATABASE_URL` are embedded in source code. A public commit would expose them.
2. **Secret printed to logs:** the `/ask` handler prints `OPENAI_API_KEY`, which can leak credentials into terminal or centralized logs.
3. **Configuration is not environment-driven:** `DEBUG` and `MAX_TOKENS` are fixed in code, so configuration changes require code edits.
4. **No health check:** there is no `/health` endpoint for a platform or load balancer to check whether the process is alive.
5. **Fixed port:** Uvicorn always listens on port `8000` instead of reading the platform-provided `PORT` environment variable.
6. **Binds only to localhost:** `host="localhost"` prevents access from outside the machine/container; production uses `0.0.0.0`.
7. **Debug reload enabled:** `reload=True` is a development setting and is not suitable for production.
8. **Uses `print()` for diagnostics:** output is unstructured and harder to filter or correlate than structured application logging.


**Code evidence:** In `develop/app.py`, lines 17–18 hardcode credentials; line 34 prints the API key; lines 51–53 bind only to localhost, fix the port, and enable reload. The production version reads config in `production/config.py`, binds using configured host/port in `production/app.py`, and exposes `/health`.
### Exercise 1.2: Run the basic version

- **Observed result:** the develop agent's root endpoint returned:

  ```json
  {"message":"Hello! Agent is running on my machine :)"}
  ```

- **POST `/ask` result:** `POST http://localhost:8000/ask?question=Hello` returned successfully: `{"answer":"Agent đang hoạt động tốt! (mock response) Hỏi thêm câu hỏi đi nhé."}`. This confirms the develop endpoint accepts the question as a query parameter.
- **Production readiness:** this successful local response alone does not establish production readiness; the develop implementation has the issues listed above.

### Exercise 1.3: Develop vs production

| Feature | Develop | Production | Why it matters |
|---|---|---|---|
| Configuration | Values such as debug and port are fixed in code | Reads settings from environment/config | The same image can be configured for local, test, and cloud environments. |
| Secrets | Fake API/database credentials are hardcoded and the API key is printed | Reads secrets from environment; does not log them | Prevents credentials from being exposed in source control and logs. |
| Network binding | Binds to `localhost` | Binds to `0.0.0.0` | Allows traffic to reach the service inside a container or deployment platform. |
| Port | Fixed at `8000` | Uses the configured `PORT` (default 8000) | Supports platforms that assign the listening port dynamically. |
| Debug/reload | Debug enabled; Uvicorn reload enabled | Debug/reload controlled by configuration and disabled by default | Avoids development behavior and extra process restarts in production. |
| Health/readiness | No health check endpoint | Provides `/health` and `/ready` | A platform can distinguish a live process from one ready to receive traffic. |
| Logging | Uses `print()` and includes a secret in logs | Structured logging without logging secrets | Makes logs easier to search while reducing credential leaks. |
| Shutdown | No explicit graceful shutdown lifecycle | Uses an application lifespan hook and handles SIGTERM | Gives in-flight work and resources a chance to shut down cleanly. |

### Part 1 discussion questions

1. **What happens if a hardcoded API key is pushed to a public GitHub repository?** Anyone who can view the repository can copy and use the key, potentially causing unauthorized access or charges. Removing it in a later commit does not remove it from Git history; revoke/rotate the exposed key and remove it from the repository history as directed by the course rules.
2. **Why is statelessness important when scaling?** Requests can be handled by different instances. If session/history state exists only in one instance's RAM, another instance cannot see it, and state is lost when that instance restarts. Shared external storage such as Redis lets instances access the same state.
3. **What does 12-factor dev/prod parity mean in practice?** Keep development, test, and production environments as similar as practical in dependencies, configuration, and service behavior, and change environment-specific settings through environment variables. This reduces surprises when deploying.
### Part 1 run evidence (student-provided)

- Production root endpoint, `GET http://localhost:8000/`:

  ```json
  {"app":"AI Agent","version":"1.0.0","environment":"development","status":"running"}
  ```

- Production health endpoint, `GET http://localhost:8000/health`:

  ```json
  {"status":"ok","uptime_seconds":129.7,"version":"1.0.0","environment":"development","timestamp":"2026-11-26T07:57:12.755258+00:00"}
  ```

- The health response reported `status: ok` and HTTP was reachable. The displayed environment is `development`, as configured locally.

### AI log

- Asked AI what `AGENT_API_KEY` means and whether an OpenAI API key was needed. AI explained that the lab's mock LLM does not require `OPENAI_API_KEY`, and that `AGENT_API_KEY` is a separate key for authenticating requests to the agent. I reviewed the local `.env` and kept the mock LLM key empty.
- Asked AI for help interpreting setup and endpoint results. AI guided me to use WSL2 and explained the observed root and health responses. I ran the commands and checked the responses myself.
- Asked AI for help answering Part 1 discussion questions and preparing CP2 Docker explanations from the repository files and my own command output. I reviewed the explanations and recorded my measured image sizes and endpoint results.
- Asked AI for CP3 command guidance and help interpreting my API key/JWT/rate-limit results. I ran the requests myself; observed 401, 200, ten successful requests, then 429 on requests 11 and 12.
- Asked AI for CP4 command guidance and help interpreting health/readiness, scaling, Redis state, and SIGTERM test output. I ran the checks myself; observed `/health` and `/ready` at HTTP 200, three instances serving one session with 10 history messages, and two requests returning HTTP 200 after sending SIGTERM.
- CP5 AI log: I asked AI to help implement the TODOs in `06-lab-complete/` for environment configuration, API key auth, Redis readiness/rate limiting/cost accounting, JSON logs, graceful shutdown, Docker/Compose, and deploy config. AI supplied and applied code edits across those files. I ran `python check_production_ready.py --static-only` with UTF-8 output enabled: all 28 static checks passed. I then ran the full checker in WSL2; it passed 43/43 checks and reported PASS 12/12. I still need to review the implementation so I can explain it myself.
- CP6 AI log: I asked AI to prepare the Render deployment configuration and explain the Railway/Render differences and Cloud Run pipeline. AI updated the nested Render Blueprint to use `06-lab-complete/` as its root and declare a managed Key Value Redis service, and drafted `DEPLOYMENT.md`. I deployed the service, configured Redis, and ran the CP6 HTTP checks; observed `/health` 200, `/ready` 200 after Redis setup, `/ask` without a key 401, and `/ask` with a key 200.
- CP7 AI log: I asked AI to continue the benchmark checkpoint. AI guided the local load/eval commands, read the generated JSON reports, added two missing knowledge-base entries to `develop/utils/mock_llm.py`, and populated `BENCHMARK_REPORT.md`. I ran the load tests and evals in WSL2; observed the final quality gate PASS at 23/23 with no regressions. I should review the code and explain how the keyword retrieval and exit-code gate work.
- CP8 AI log: I asked AI to complete the observability checkpoint. AI fixed the production Dockerfile's Python user-site path so the non-root container could import its dependencies, ran the Compose stack, Locust headless scale and fault-injection runs, captured Grafana/Jaeger/Prometheus screenshots, and filled the CP8 report from generated CSVs and trace/log output. Observed two Prometheus alerts firing together, `promtool test rules` SUCCESS, and similar `/ask` throughput at one and three replicas. I should review the Dockerfile change, alert behavior, and measured results so I can explain them myself.

## Part 2: Docker

### Exercise 2.1: Basic Dockerfile questions

1. **Base image:** `python:3.11`.
2. **Working directory:** `/app` inside the container (`WORKDIR /app`).
3. **Why copy `requirements.txt` first?** Docker can reuse the dependency-install layer when application source changes but dependencies do not. This makes later builds faster.
4. **CMD vs ENTRYPOINT:** `ENTRYPOINT` fixes the main executable while `CMD` supplies a default command or arguments; command-line arguments to `docker run` replace `CMD` (and can be combined with `ENTRYPOINT`). This Dockerfile uses `CMD ["python", "app.py"]` and has no `ENTRYPOINT`.

### Exercise 2.2: Build and run basic image

- Image tag: `agent-develop:latest`.
- Docker reported **CONTENT SIZE: 426 MB** and **DISK USAGE: 1.67 GB**. Record both because the CLI distinguishes stored image content from its disk usage.
- Container was started with ID `63519ea6c54c285f2625071a12f825f4c72e14be605f9d4c377e5cecefdbc746` using `docker run -d --name agent-develop -p 8000:8000 agent-develop`; it returned the health response below before it was stopped and removed for the Compose exercise.
- `GET http://localhost:8000/health` returned `{"status":"ok","uptime_seconds":11.4,"container":true}`.
- Difference in size vs production: pending production image measurement.

### Exercise 2.3: Multi-stage production image

- **Stage 1 (`builder`):** installs build dependencies and Python requirements into `/root/.local`.
- **Stage 2 (`runtime`):** starts from a clean `python:3.11-slim`, copies installed packages and only the app files, then runs as non-root `appuser`.
- **Why smaller:** the final image excludes the full builder image and its build tools, and uses the slim Python base.
- Docker reported production **CONTENT SIZE: 57.4 MB** and **DISK USAGE: 240 MB**.
- Comparing the same `CONTENT SIZE` column: develop 426 MB vs production 57.4 MB, a reduction of approximately **86.5%** (`(426 - 57.4) / 426 × 100`).

### Exercise 2.4: Docker Compose architecture

```mermaid
graph LR
  Client --> Nginx
  Nginx --> Agent[Agent FastAPI]
  Agent --> Redis
  Agent --> Qdrant
```

Nginx publishes ports 80 and 443 and forwards HTTP requests to the agent over the internal Compose network. The agent uses Redis for cache/session/rate-limit state and Qdrant as the vector database. Redis and Qdrant have persistent named volumes and health checks. Compose declares these four services; the agent waits for Redis and Qdrant health before starting.

- Compose stack started with project `k5-day14-docker`. `docker compose ... ps` showed `agent`, `nginx`, `qdrant`, and `redis` running; Redis and Qdrant were healthy while the agent was initially `health: starting`.
- `curl.exe http://localhost/health` through Nginx returned `{"status":"ok","uptime_seconds":15.7,"version":"2.0.0","timestamp":"2026-11-26T08:25:50.207291"}`. This confirms the agent health endpoint was reachable through the reverse proxy.
- Compose warned that the top-level `version` attribute is obsolete and ignored by this Docker Compose version; it did not prevent the stack from starting.
- **Discussion — layer ordering:** copy requirements and install dependencies before copying source so source-only edits do not invalidate the dependency layer.
- **Discussion — `.dockerignore`:** exclude virtual environments, caches, editor/OS files, Git metadata, docs/tests where not needed, and especially `.env`/secrets. Excluding venv avoids copying host-specific packages; excluding `.env` prevents leaking secrets into the image/build context.
- **Discussion — mount a data directory:** use a bind mount or named volume, e.g. `docker run -v "${PWD}/data:/app/data" ...`; in Compose, declare `volumes: - ./data:/app/data` (or a named volume).

## Part 3: Cloud Deployment

### Exercise 3.1–3.2: Platform and configuration

- Selected **Render Blueprint** as the deployment platform. `06-lab-complete/render.yaml` defines the Docker web service and its Render Key Value (Redis) service; the service root and Docker context point to `06-lab-complete/`.
- `railway.toml` configures the Dockerfile builder and `/health` deployment health check. `render.yaml` describes the web service, health check, secret prompt, and managed Redis connection. Railway configures deployment behavior in TOML; Render Blueprint YAML declares connected services and environment-variable references.
- Public URL: `https://k5-l3b-day14-dangkhachoangminh.onrender.com`.
- Observed deployment checks: `GET /health` → **200**; `GET /ready` initially returned **503**, then **200** after Redis configuration; `POST /ask` without an API key → **401**; `POST /ask` with the configured API key → **200**.

### Exercise 3.3: Cloud Run pipeline

`cloudbuild.yaml` runs tests, builds and tags the Docker image with the commit SHA and `latest`, pushes both tags, then deploys that image to Cloud Run in `asia-southeast1` with scaling and resource limits. `service.yaml` describes the Cloud Run service, public ingress, container port, autoscaling, environment/secrets, and health probes. No Cloud Run deployment was performed.

## Part 4: API Security

### Exercise 4.1: API key authentication

Started the develop server with `AGENT_API_KEY=secret-key-123 python app.py`.

- **Without API key:** `POST /ask` returned **401 Unauthorized** with `{"detail":"Missing API key. Include header: X-API-Key: <your-key>"}`.
- **With `X-API-Key: secret-key-123`:** `POST /ask` returned **200 OK** and a mock agent answer. The captured response was truncated in the terminal paste after `...OpenAI/Anth`; preserve the full response if needed.
- The key is checked by the `verify_api_key` dependency, attached to `/ask` with `Depends(verify_api_key)`. If a supplied key is wrong, the code returns **403** (not measured in this run). To rotate a real key, generate a new secret, update the deployment environment/config, deploy it, and revoke the old value; never commit it.

This demonstrates that the endpoint rejects unauthenticated requests and accepts a request carrying the configured key.

### Exercise 4.2: JWT authentication

- Obtained a JWT from `POST /auth/token` using the lab account `student` (token intentionally not copied here).
- JWT flow: credentials are checked, then the server signs a token containing the username, role, and expiry. Protected requests send it as `Authorization: Bearer <token>`; the server verifies the signature and expiry before allowing the request.

### Exercise 4.3: Rate limiting

- Algorithm: **sliding window** using per-user request timestamps over a 60-second window.
- Student/user limit: **10 requests per minute**. Admin limit: **100 requests per minute**; the app selects this higher limit for the `admin` role.
- Observed with the student token: requests 1–10 returned **200**, and requests 11–12 returned **429**.
- Rate limiting limits request frequency; it does not cap total spending if individual requests have different token costs.

### Exercise 4.4: Cost guard

- The provided `cost_guard.py` tracks estimated input/output token usage and cost per user per day, warns at 80% of budget, and checks the budget before calling the mock LLM.
- Configured limits in this sample: **$1/day per user** and **$10/day globally**. A per-user budget overrun returns **402**; a global budget overrun returns **503**. Usage is in memory in this demo; a real scaled service should store shared budget state in Redis or a database.
- Rate limiting and cost guard are both needed: rate limiting caps request volume, while cost guard caps accumulated spend. Neither alone controls both risks.
- This exercise reviewed the repository's existing implementation; no budget-exceeded response was generated during my run.

### Part 4 discussion questions

1. **API key vs JWT vs OAuth2:** use an API key for simple service-to-service or controlled internal access; use JWT when clients need signed identity/role claims with expiry and stateless verification; use OAuth2 when delegated authorization, third-party clients, scopes, or a standard authorization flow is needed.
2. **Rate limit choice:** set limits from expected legitimate traffic, model latency/cost, and service capacity; use separate quotas by role/tier and tune from measured traffic. The lab's sample uses 10 requests/minute for a user and 100/minute for an admin.
3. **If a key leaks:** revoke/rotate it immediately, inspect usage/logs for abuse, update dependent services, and keep secrets out of source control and logs. If committed, removing the file alone is insufficient because Git history retains it.

## Part 5: Scaling & Reliability

### Exercise 5.1: Health and readiness checks

- **Liveness (`GET /health`):** reports whether the process is alive; an orchestrator can restart it when this check fails.
- **Readiness (`GET /ready`):** reports whether the service is ready to accept traffic; a load balancer should stop routing new traffic when it fails (for example while starting or shutting down).
- Observed `GET /health`: **200 OK**, `status: ok`; memory check was `ok` with `used_percent: 16.7`.
- Observed `GET /ready`: **200 OK**, `{"ready":true,"in_flight_requests":1}`.

### Exercise 5.2: Graceful shutdown

- The develop app tracks in-flight requests and its lifespan shutdown waits for them to finish (up to 30 seconds) after shutdown begins. During the test, SIGTERM was sent to server PID `2312` while two `/ask` requests were in flight; both saved responses ended with **HTTP 200**. The server shutdown log was not captured in the submitted output.

### Exercise 5.3–5.5: Stateless design, load balancing, and test

- Started the Compose stack with project `k5-day14-scaling` and three agent instances behind Nginx on port 8080, with Redis for shared session state.
- `python3 test_stateless.py` sent five turns in one session. The requests were served by three instance IDs: `instance-eccedd`, `instance-01f52a`, and `instance-2173a9`.
- The history endpoint returned **10 messages** (five user messages and five assistant messages), and the script confirmed history was preserved across instances via Redis.
- **Why state in RAM breaks when scaling:** each instance has separate memory, so a later request routed to another instance cannot see the first instance's session. Shared Redis lets all instances read/write the same conversation state.

## Part 6: Final Project

### Production readiness checker

Final run: `python check_production_ready.py` in WSL2 / `06-lab-complete/`.

```text
📋 Checklist Deliverable
✅ Dockerfile (multi-stage, < 500 MB)
✅ docker-compose.yml (agent + redis)
✅ .dockerignore
✅ Health check endpoint (GET /health)
✅ Readiness endpoint (GET /ready)
✅ API Key authentication
✅ Rate limiting
✅ Cost guard
✅ Config từ environment variables
✅ Structured logging
✅ Graceful shutdown
✅ Public URL ready (Railway / Render config)

Result: 12/12 tiêu chí đạt · 43/43 checks passed
🎉 PASS 12/12 — PRODUCTION READY!
```

- Docker image size: **238 MB**.
- Graceful Docker shutdown: exit code **0**, completed in **0.9 s**.
- Runtime checks also verified Redis-backed rate-limit state after agent restart, `/ready` returning 503 when Redis is unavailable while `/health` stays 200, API-key auth, rate limit, and cost guard.
- Before submission, I will review the AI-assisted implementation and ensure I can explain each changed file to the Lab Coach.

## Part 7: Benchmark & Observability

### Local benchmark (agent v2)

| Concurrency | RPS | p95 | p99 | Error rate | SLO |
|---:|---:|---:|---:|---:|---|
| 1 | 4.12 | 221.2 ms | 1694.2 ms | 0.33% | Pass |
| 10 | 37.03 | 222.8 ms | 1699.2 ms | 2.00% | Pass |
| 50 | 117.54 | 291.0 ms | 1722.7 ms | 0.00% | Pass |
| 100 | 42.14 | 5049.1 ms | 5298.8 ms | 1.00% | Fail: p95 |

At concurrency 100, p95 exceeded the 500 ms SLO and throughput fell, while p99 was already high at lower concurrency due to the mock slow tail.

### Tail latency (`300` requests, concurrency `20`)

| `MOCK_SLOW_RATE` | Average | p95 | p99 |
|---:|---:|---:|---:|
| 0 | 191.6 ms | 221.7 ms | 234.0 ms |
| 0.03 | 253.9 ms | 235.2 ms | 1708.5 ms |
| 0.1 | 368.1 ms | 1702.7 ms | 1716.8 ms |

### Quality eval (23 questions)

| Version | Accuracy | Avg tokens/question | Total cost | Cost/correct answer | Quality gate |
|---|---:|---:|---:|---:|---|
| v1 | 1/23 (4.3%) | 57.2 | $0.000405 | $0.00040515 | Fail |
| v2, before KB fix | 21/23 (91.3%) | 109.3 | $0.000764 | $0.00003639 | Pass at 80% |
| v2, after KB fix | 23/23 (100%) | 114.8 | $0.000800 | $0.00003479 | Pass at 100%, no regression |

I added KB entries for `security-02` (JWT vs API key) and `scaling-03` (Kubernetes HPA metrics). The final eval report was `eval_v2_fixed.json`.

### Production observability and scaling

Locust headless, 100 users for 2 minutes:

| Agent instances | `/ask` RPS | p50 | p95 | p99 | Failures |
|---:|---:|---:|---:|---:|---:|
| 1 | 59.48 | 200 ms | 280 ms | 1700 ms | 64/7069 (0.90%) |
| 3 | 59.90 | 200 ms | 290 ms | 1700 ms | 68/7123 (0.95%) |

Scaling from one to three instances barely changed throughput or p95; request pacing and mock LLM latency remained limiting factors. Fault injection fired `AgentHighErrorRate`, `AgentHighLatencyP95`, `LLMCostBurnRateHigh` (about $15.42/hour with `mock-llm-large`), and `AgentInstanceDown`. Switching to v1 caused no infrastructure alert; the version and retrieval metrics changed instead. `promtool test rules` passed.

Screenshots: `screenshots/grafana-load.png`, `screenshots/jaeger-slow-trace.png`, `screenshots/jaeger-error-trace.png`, and `screenshots/prometheus-alert-firing.png`. The trace IDs and matching JSON logs are recorded in `BENCHMARK_REPORT.md`.




