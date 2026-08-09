# Deployment Guide

## Status

This project is **Deployment Ready**, not deployed. No live URL, staging
environment, or production traffic exists yet. The instructions below
describe how *you* (or a hiring team evaluating this repo) would deploy it.

## Option A — Docker Compose (single host)

```bash
cp .env.example .env   # fill in real secrets
docker compose up --build -d
```

Suitable for a demo VM or small single-tenant deployment. Not horizontally
scalable as-is (no load balancer, single Postgres instance with a local
volume).

## Option B — AWS (reference architecture, not provisioned)

```mermaid
flowchart LR
    Internet --> ALB[Application Load Balancer]
    ALB --> ECS[ECS Fargate: FastAPI containers]
    ECS --> RDS[(RDS PostgreSQL)]
    ECS --> ElastiCache[(ElastiCache Redis)]
    ECS --> CW[CloudWatch Logs/Metrics]
    N8NCloud[n8n Cloud/Self-hosted] -->|signed webhook| ALB
```

- **ECS Fargate** running the same `docker/Dockerfile` image, scaled on
  CPU/request count.
- **RDS PostgreSQL** replacing the local Postgres container; enable
  automated backups and encryption at rest.
- **ElastiCache Redis** replacing the local Redis container.
- **Secrets Manager** (not `.env`) for `API_KEY`, `ANTHROPIC_API_KEY`,
  `N8N_WEBHOOK_SECRET`, CRM tokens.
- **CloudWatch** for the structured JSON logs already emitted by `structlog`.
- **API Gateway** in front of the MCP server's Streamable HTTP endpoint if
  it needs to be reachable outside the VPC.

None of the above is currently provisioned — this section documents the
intended path, not a claim of live infrastructure.

## Health Checks

- `GET /health` — liveness (used by the Dockerfile `HEALTHCHECK` and should
  be used by any load balancer target group).
- `GET /ready` — readiness (extend to actually ping Postgres/Redis before
  returning 200 in a production deployment).

## Migrations

Switch from `Base.metadata.create_all` (used in `app/main.py` for local dev
convenience) to Alembic-managed migrations before any production deploy:

```bash
alembic init alembic
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```

## Restart Strategy

`docker-compose.yml` sets `restart: unless-stopped` on the API service. In
ECS/Kubernetes, rely on the platform's own restart/rollout policies instead.
