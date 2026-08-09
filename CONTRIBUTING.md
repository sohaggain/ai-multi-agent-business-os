# Contributing

This is a personal portfolio project by Sohag Gain (AI Smart Galaxy), but the
usual open-source hygiene applies if you fork or extend it.

## Local setup
1. `python -m venv .venv && source .venv/bin/activate`
2. `pip install -r requirements-dev.txt`
3. `cp .env.example .env` and fill in what you need (defaults work with `CRM_PROVIDER=fake`
   and no LLM key for running the offline test suite).
4. `docker compose up -d postgres redis`
5. `uvicorn app.main:app --app-dir src --reload`

## Before opening a PR
- `ruff check src tests`
- `mypy src`
- `pytest`
- Update `CHANGELOG.md` under `[Unreleased]`.
- Do not commit secrets, `.env`, or real API responses containing customer data.

## Commit style
Conventional commits preferred: `feat:`, `fix:`, `docs:`, `test:`, `refactor:`.
