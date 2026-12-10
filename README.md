# Job Tracker Pro

A small web app for running a job search like a project: track applications,
outreach to people at companies, and LinkedIn posts, and see how each week
compares to the targets you set.

Built with **FastAPI**, **PostgreSQL** (SQLAlchemy 2 + Alembic), and a
server-rendered UI using **Jinja2 + HTMX**.

> Status: early development. v1 is single-user and runs locally.

## Features (v1)

- [ ] Applications with a status pipeline and full status history
- [ ] Contacts and outreach messages, linked to applications
- [ ] LinkedIn post planning and engagement tracking
- [ ] Customizable weekly targets (amount + weekdays per activity)
- [ ] "This week" dashboard with a follow-up queue
- [ ] Pipeline stats and CSV export

## Quick start (Docker)

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
docker compose up --build
```

Then open http://localhost:8000 for the app, or http://localhost:8000/docs
for the interactive API docs.

## Local development (without running the app in Docker)

Run only Postgres in Docker and the app on your machine, which gives faster
reloads and easier debugging. The Docker Postgres is exposed on port 5433, so it
doesn't clash with a locally installed Postgres on 5432.

```bash
docker compose up -d db
python -m venv .venv
.venv\Scripts\activate          # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements-dev.txt
copy .env.example .env          # macOS/Linux: cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

## Common commands

| Task | Command |
| --- | --- |
| Run tests (in Docker) | `docker compose exec app pytest` |
| Run tests (local venv) | `pytest` |
| Lint / format | `ruff check .` / `ruff format .` |
| New migration after changing models | `docker compose exec app alembic revision --autogenerate -m "add applications"` |
| Apply migrations | `docker compose exec app alembic upgrade head` |

## Project layout

```
app/
  main.py         FastAPI app, mounts routers and static files
  config.py       Settings from environment / .env
  db.py           Engine, session, Base, get_db dependency
  models/         SQLAlchemy models (tables)
  schemas/        Pydantic request/response shapes
  routers/        Route handlers: JSON API under /api, HTML pages in pages.py
  services/       Business logic (weekly progress, follow-ups, stats)
  templates/      Jinja2 templates (HTMX for interactivity)
  static/         CSS
alembic/          Database migrations
tests/            pytest suite
```

## Roadmap

1. Foundation: project structure, Docker, migrations, CI ✅
2. Applications API: companies ✅, applications ✅, status history
3. Outreach, posts and weekly targets API, this-week endpoint
4. UI: dashboard, lists and quick-add forms
5. Stats, CSV export, demo data, screenshots

v2: user accounts and a hosted demo.
