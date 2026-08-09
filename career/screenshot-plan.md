# Screenshot Capture Plan

1. `01-swagger-docs.png` — `/docs` Swagger UI showing all endpoints
2. `02-start-run-response.png` — `POST /api/v1/runs` request + response in the REST client
3. `03-run-status-awaiting-approval.png` — `GET /api/v1/runs/{id}` showing `awaiting_crm_approval`
4. `04-approve-crm-response.png` — approval endpoint response moving status forward
5. `05-final-report.png` — completed run's `report` state (score, summary, next action)
6. `06-docker-compose-up.png` — terminal output of `docker compose up --build`
7. `07-ci-passing.png` — GitHub Actions run, all green

Save all to `docs/screenshots/` using the exact filenames above.
