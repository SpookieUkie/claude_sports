---
id: ADR-001
title: "Platform: Python web app"
status: accepted
date: 2026-12-10
task: TASK-001-01
---

# ADR-001: Platform

## Context
The product replaces an Excel workbook that fetches data from five websites and joins it with lookup formulas. Curtis chose between a Python web app, Python that fills Excel, and a TypeScript/Next.js app.

## Decision
Python ≥ 3.12, SQLAlchemy 2 on SQLite, FastAPI with server-rendered Jinja2 templates and a small amount of vanilla JS, pytest + ruff, argparse CLI (`nhl`). Chosen by Curtis on 2026-12-10.

## Consequences
- Scrapers and the calculation engine share one language.
- No front-end build step.
- Schema is created with `Base.metadata.create_all` for now; Alembic migrations are deferred until the schema stabilises (deviation from the FEAT-001 spec, noted in TASK-001-02).
