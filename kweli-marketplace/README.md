# KWELI marketplace

Land and homes in Uganda. Without Fear.

| Part | Technology | Folder |
|---|---|---|
| Website | Next.js, React, TypeScript, Tailwind CSS | `frontend/` |
| API | Python, FastAPI | `backend/` |
| Database | PostgreSQL, in Docker | |
| Documentation | Start at [docs/README.md](docs/README.md) | `docs/` |

## Start

You need Docker Desktop running. In PowerShell, from this folder:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

The first time, and after each update, also run these in a second window:

```powershell
docker compose exec api alembic upgrade head
docker compose exec api python -m app.seeds.uganda
```

| Open | What it is |
|---|---|
| http://localhost:3000 | Website |
| http://localhost:3000/status | It should say "API: ok" and "Database: ok" |
| http://localhost:8000/docs | API documentation |
| http://localhost:8025 | Emails the system would have sent |

Stop with `Ctrl+C`. Start again later with `docker compose up`.

## Everyday commands

Run these from this folder while the system is running.

| Purpose | Command |
|---|---|
| API tests | `docker compose exec api pytest` |
| API style and types | `docker compose exec api ruff check .` and `docker compose exec api mypy app tests` |
| Do models and database agree? | `docker compose exec api alembic check` |
| Load invented listings, and get a password for their seller | `docker compose exec api python -m app.seeds.sample` |
| Load 10,000 invented listings. `--count 0` removes them | `docker compose exec api python -m app.seeds.sample --count 10000` |
| Website tests | `docker compose exec web npm test -- --run` |
| Website style and types | `docker compose exec web npm run lint` and `docker compose exec web npm run typecheck` |
| See messages from one part | `docker compose logs -f api` |
| Rebuild after packages change | `docker compose up --build --renew-anon-volumes` |
| Delete the local database and files | `docker compose down -v`. **This cannot be undone** |

## Rules

- Never commit `.env`. Only `.env.example` belongs in Git, and it holds no real secrets.
- Work on a branch and open a pull request. `main` must always work.
- Update [docs/PROGRESS.md](docs/PROGRESS.md) and [docs/REQUIREMENTS_STATUS.md](docs/REQUIREMENTS_STATUS.md) with each phase.
