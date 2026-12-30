# Phase 0 guide: start KWELI on your computer

**Goal:** the website, API and database run together on your Windows 11 PC, and the code is safely on GitHub.

## Step 1. Install the tools

Skip anything you already have. **Folder:** any. **PowerShell:**

```powershell
winget install --id Git.Git -e
winget install --id Docker.DockerDesktop -e
winget install --id Microsoft.VisualStudioCode -e
winget install --id OpenJS.NodeJS.LTS -e
wsl --install
```

Restart the computer, open Docker Desktop, and wait until it says the engine is running. These installs need administrator rights. If this is a work computer, check with your IT team first.

**Check:**

```powershell
git --version
docker version
```

**Expect:** a version for each. `docker version` must show both *Client* and *Server*.

## Step 2. Unpack the project

**Folder:** where you downloaded the zip.

```powershell
New-Item -ItemType Directory -Force C:\dev | Out-Null
Expand-Archive .\kweli-marketplace-phase-0.zip -DestinationPath C:\dev
cd C:\dev\kweli-marketplace
code .
```

**Expect:** VS Code opens with `backend`, `frontend`, `docs` and `docker-compose.yml`. Avoid OneDrive folders, which slow Docker down and lock files.

## Step 3. Start everything

**Folder:** `C:\dev\kweli-marketplace`

```powershell
Copy-Item .env.example .env
docker compose up --build
```

The first start downloads several hundred megabytes. Later starts are much quicker.

**Expect:** messages from `db`, `storage`, `mail`, `api` and `web`, ending with the website's *Ready* message. Leave this window open.

| Open in your browser | Expect |
|---|---|
| http://localhost:3000 | KWELI in gold on deep green, and "API: ok" |
| http://localhost:8000/docs | The API page with one Health endpoint |
| http://localhost:8025 | An empty mailbox |

## Step 4. Run the tests

Open a **second** PowerShell window. **Folder:** `C:\dev\kweli-marketplace`

```powershell
docker compose exec api pytest
docker compose exec web npm test -- --run
```

**Expect:** `4 passed` for the API and `3 passed` for the website.

## Step 5. See live reload

In VS Code, open `frontend/src/app/page.tsx`, change `Without Fear.` to anything, and save. The browser updates within a few seconds. Change it back.

## Step 6. Put the code on GitHub

1. At https://github.com/new, create a repository named `kweli-marketplace`. Choose **Private**. Add no README, licence or .gitignore, because the project has them.
2. **Folder:** `C:\dev\kweli-marketplace`

```powershell
git init -b main
git add .
git status --short | Select-String "\.env$"
```

**Expect:** the last command prints nothing. If it prints `.env`, stop, because the file with your password would be uploaded.

```powershell
git commit -m "chore: set up project foundation"
git remote add origin https://github.com/YOUR-ACCOUNT/kweli-marketplace.git
git push -u origin main
```

If Git asks who you are, run `git config --global user.name "Your Name"` and `git config --global user.email "your address"`, then commit again.

**Expect:** the code appears on GitHub. Under **Actions**, the CI run finishes with three green ticks: backend, frontend and containers.

## How it works

```mermaid
flowchart LR
  B[Your browser] -->|localhost:3000| W[web: Next.js]
  W -->|/api/v1| A[api: FastAPI]
  A -.->|from Phase 2| D[(db: PostgreSQL)]
```

| File | What it does |
|---|---|
| `docker-compose.yml` | Lists the five containers and how they connect. Inside Docker, `db` and `api` are addresses |
| `backend/app/main.py` | Creates the API. `@health_router.get("/health")` turns the function below it into an endpoint |
| `backend/app/core/config.py` | Reads settings. A missing one stops the API and names it |
| `frontend/src/app/page.tsx` | The page at `/`. It is a React component: a function that returns what to show. It runs on the server, so it can call the API directly |
| `frontend/src/proxy.ts` | Forwards `/api/v1` to the private API, so the browser sees one website |

Two pieces of TypeScript you will see: `status: ApiStatus` declares what a value may be, like a Python type hint. `await` waits for an answer, exactly as in Python.

## If something goes wrong

| You see | Do this |
|---|---|
| `Copy .env.example to .env first` | Run the `Copy-Item` command in step 3 |
| `Cannot connect to the Docker daemon` or a `dockerDesktopLinuxEngine` error | Start Docker Desktop and wait until the engine is running |
| `port is already allocated` or `ports are not available` | Another program uses 3000, 8000, 8025, 10000 or 5433. Close it. For the database only, change `DB_PORT` in `.env` |
| "API: not reachable" | Run `docker compose logs api` and read the last lines |
| `Virtualization` or WSL errors | Turn on virtualisation in the BIOS, run `wsl --update`, restart |
| Edits do not appear | Check that `DEV_POLLING=true` is in `.env`, then `docker compose up` again |
| Password error after changing `.env` | The database keeps its first password. `docker compose down -v` resets it and **deletes local data** |

## Done when

- [ ] http://localhost:3000 shows "API: ok"
- [ ] Both test commands pass
- [ ] The private repository is on GitHub and `.env` is not in it
- [ ] CI shows three green ticks
