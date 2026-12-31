# KWELI Deployment and DevOps

Goal: the least infrastructure that is safe. The Docker Compose file and `ci.yml` are the tested Phase 0 versions. The Azure parts are designs for Phase 12.

## 1. Versions

Current stable releases seen in the npm and PyPI registries on 30 December 2026:

| Component | Version seen | Plan |
|---|---|---|
| Next.js | 16.5.3 | 16.x, the [Active LTS line](https://nextjs.org/support-policy) |
| React | 19.3.1 | The version Next.js installs |
| TypeScript | 7.1.2 | 6.0.3, because `eslint-config-next` 16.5.3 requires a version below 6.1 |
| Tailwind CSS | 4.3.5 | 4.x |
| FastAPI | 0.170.4 | Pin exactly |
| SQLAlchemy, Alembic, Pydantic | 2.1.10, 1.20.1, 2.14.4 | Pin exactly |
| PostgreSQL | Tested here on 16 | 17, if Azure offers it in the chosen region. Use the same major version everywhere |

Check again when Phase 0 starts. Lock files hold exact versions from then on.

## 2. Local development on Windows 11

| Container | Purpose | Address |
|---|---|---|
| `web` | Next.js with live reload | http://localhost:3000 |
| `api` | FastAPI with live reload | http://localhost:8000/docs |
| `db` | PostgreSQL | localhost:5433 |
| `storage` | Azurite, a local stand-in for Blob Storage | localhost:10000 |
| `mail` | Mailpit, shows every email instead of sending it | http://localhost:8025 |

```yaml
# docker-compose.yml
name: kweli

services:
  db:
    image: postgres:17
    environment:
      POSTGRES_DB: kweli
      POSTGRES_USER: kweli
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?Copy .env.example to .env first}
    ports: ["127.0.0.1:${DB_PORT:-5433}:5432"]
    volumes: ["db-data:/var/lib/postgresql/data"]
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U kweli -d kweli"]
      interval: 5s
      timeout: 3s
      retries: 12

  storage: # stands in for Azure Blob Storage
    image: mcr.microsoft.com/azure-storage/azurite:latest
    command: azurite-blob --blobHost 0.0.0.0 --location /data
    ports: ["127.0.0.1:10000:10000"]
    volumes: ["blob-data:/data"]

  mail: # shows emails at http://localhost:8025 instead of sending them
    image: axllent/mailpit:latest
    ports: ["127.0.0.1:8025:8025"]

  api:
    build:
      context: ./backend
      target: dev
    environment:
      APP_ENV: ${APP_ENV:-development}
      SITE_URL: ${SITE_URL:-http://localhost:3000}
      DATABASE_URL: postgresql+psycopg://kweli:${POSTGRES_PASSWORD}@db:5432/kweli
      WATCHFILES_FORCE_POLLING: ${DEV_POLLING:-true}
    ports: ["127.0.0.1:8000:8000"]
    volumes: ["./backend:/app"]
    depends_on:
      db:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/api/v1/health', timeout=2)"]
      interval: 5s
      timeout: 4s
      retries: 12

  web:
    build:
      context: ./frontend
      target: dev
    environment:
      API_INTERNAL_URL: http://api:8000
      SITE_URL: ${SITE_URL:-http://localhost:3000}
      DEV_POLLING: ${DEV_POLLING:-true}
    ports: ["127.0.0.1:3000:3000"]
    volumes:
      - ./frontend:/app
      - /app/node_modules # keep the container's own Linux packages
      - /app/.next
    depends_on:
      api:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "node", "-e", "fetch('http://127.0.0.1:3000/').then(r => process.exit(r.ok ? 0 : 1), () => process.exit(1))"]
      interval: 10s
      timeout: 9s
      retries: 12

volumes:
  db-data:
  blob-data:
```

Ports bind to `127.0.0.1`, so other devices on your network cannot reach them. Live reload works from a Windows drive because `DEV_POLLING=true` checks files every second. Inside WSL 2 it can be `false`, which uses less processor time.

## 3. Environment variables

`.env.example` holds names and safe defaults only. `.env` is ignored by Git.

| Name | Example | Used by |
|---|---|---|
| `APP_ENV` | `development` | API, web |
| `DATABASE_URL` | Built by Docker Compose from `POSTGRES_PASSWORD` | API |
| `POSTGRES_PASSWORD` | generate one | Database |
| `API_INTERNAL_URL` | `http://api:8000` | Web, to forward `/api/v1` |
| `SITE_URL` | `http://localhost:3000` | Links, allowed origin. Needed by the API and the website |
| `FIELD_ENCRYPTION_KEY` | generate one, 32 characters or more. Losing it means every two-step login must be set up again | API |
| `STORAGE_CONNECTION_STRING` | Set by Docker Compose to the local storage, with the key Microsoft publishes for it. In Azure, Phase 12 replaces it with a managed identity | API |
| `STORAGE_PUBLIC_URL` | `http://127.0.0.1:10000/devstoreaccount1`. The address where browsers reach the storage | API |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `EMAIL_FROM` | `mail` and `1025` locally. SMTP works with nearly every email provider | API |
| `SMS_PROVIDER` | `log` prints the message in the API log, in development only. A real provider and its key are added before launch | API |
| `NEXT_PUBLIC_MAPS_KEY` | restricted to the domain | Web. **Anything named `NEXT_PUBLIC_` is visible to everyone** |
| `WHATSAPP_NUMBER` | KWELI's number | API |

The website must always sit behind the hosting platform's own entrance. The API limits attempts by the last address in `X-Forwarded-For`, which that entrance adds. Check this on staging before launch.

In Azure, secrets come from Key Vault through a managed identity. Storage uses identity, not a key.

## 4. Azure architecture

```mermaid
flowchart TB
  DNS[Domain and managed TLS certificate] --> WEB
  subgraph RG[Resource group: kweli-production]
    subgraph ENV[Container Apps environment]
      WEB[web, public] --> API[api, internal]
      JOB[job, every 5 minutes]
      MIG[migration job, on release]
    end
    API --> PG[(PostgreSQL Flexible Server)]
    JOB --> PG
    MIG --> PG
    API --> ST[(Storage account)]
    JOB --> ST
    API --> KV[Key Vault]
    ENV --> LOG[Log Analytics and alerts]
    ACR[Container Registry] --> ENV
  end
  GH[GitHub Actions] -->|OIDC, no stored password| ACR
```

| Choice | Reason |
|---|---|
| Container Apps | Runs the same containers as your PC, provides HTTPS, scaling and rollback without managing servers |
| PostgreSQL Flexible Server, burstable size | Managed backups and patches |
| South Africa North [A] | Closest Azure region to Uganda that we know offers these services. Subject to L4 |
| No CDN or firewall product at first | Cost. Add Cloudflare or Azure Front Door if traffic or attacks justify it |
| Bicep files | The environment can be rebuilt and reviewed |

**Blob Storage:** containers `public-images`, `private-docs`, `uploads`. Public access is allowed only on the first. Turn on soft delete and versioning for 30 days, a 24-hour deletion rule on `uploads`, and CORS only for the KWELI domain. The API's identity gets *Storage Blob Data Contributor* and nothing wider.

**Database extensions:** `citext` and `pg_trgm` must be added to the server's allow-list before the first migration.

## 5. Staging and production

| | Staging | Production |
|---|---|---|
| Web and API copies | 0 to 1, sleeps when idle | 1 to 3 |
| Database | Smallest, stopped when unused | Burstable, 14-day restore |
| Access | Login required, not indexed | Public |
| Release | Automatic from `main` | Manual approval in GitHub |

## 6. Pipeline

```yaml
# .github/workflows/ci.yml
name: CI
on:
  pull_request:
  push:
    branches: [main]

permissions:
  contents: read

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

# Actions are pinned to exact commits, so a changed tag cannot run new code here.
jobs:
  backend:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    defaults: { run: { working-directory: backend } }
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2
      - run: uv sync --frozen
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run mypy app tests
      - run: uv run pytest --cov=app --cov-fail-under=80
      - run: uv run pip-audit

  frontend:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    env: { NEXT_TELEMETRY_DISABLED: "1" }
    defaults: { run: { working-directory: frontend } }
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
        with:
          node-version: 24
          cache: npm
          cache-dependency-path: frontend/package-lock.json
      - run: npm ci
      - run: npm run lint
      - run: npm run typecheck
      - run: npm test -- --run
      - run: npm run build
      - run: npm audit --audit-level=high

  # Proves that a fresh copy starts with the commands in the README.
  containers:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
      - run: cp .env.example .env
      - run: docker compose up --build --detach --wait --wait-timeout 300
      - run: curl --fail --silent http://localhost:3000/api/v1/health
      - run: curl --fail --silent http://localhost:3000 | grep --quiet KWELI
      - if: failure()
        run: docker compose logs
```

From Phase 2 the backend job also gets a PostgreSQL service and checks migrations. `deploy.yml` runs after CI on `main`:

1. Build both images once, tagged with the commit. Production uses the same images as staging.
2. Sign in to Azure with OIDC, so no Azure password is stored in GitHub.
3. Run the migration job in staging, deploy, then run health checks and end-to-end tests.
4. Wait for your approval.
5. Run the migration job in production, start the new version without traffic, check `/health/ready`, then move traffic to it.

## 7. Migrations and rollback

- Migrations run before new code and must also work with the old code (expand, then contract).
- **Application rollback:** send traffic back to the previous Container Apps revision. No rebuild is needed.
- **Database rollback:** correct it with a new migration. Restore from backup only for real data loss, because a restore also discards genuine new data.
- Before a risky migration, note the time so that point-in-time restore has a clear target.

## 8. Backups

| What | How | Kept |
|---|---|---|
| Database | Azure automatic, any point in time | 14 days |
| Database copy | Weekly encrypted dump to a separate storage account | 90 days |
| Files | Versioning and soft delete | 30 days |
| Code and infrastructure | GitHub, plus a clone on your PC | |

Restore rehearsal: before launch, then quarterly. Target 8 hours (NFR-5).

## 9. Monitoring

JSON logs carry a request number, user ID and duration, and no personal content. Alerts go to email first:

| Alert | Threshold |
|---|---|
| Site unreachable | 2 failures, checked every 5 minutes |
| Server errors | Above 2% for 5 minutes |
| Database storage or CPU | Above 80% for 15 minutes |
| Failed notifications | Any after the last retry |
| Scheduled job missed | 15 minutes without a run |
| Azure spending | 50%, 80% and 100% of the monthly budget |

## 10. Monthly running cost

**These are estimates in US dollars, not quotations.** Azure unit prices are the pay-as-you-go rates for South Africa North from Microsoft's [public price list](https://prices.azure.com/api/retail/prices), read on 30 December 2026, before tax. How much KWELI will use is my assumption. Lines marked * are general estimates without a checked price.

| Item | Basis | Estimate |
|---|---|---|
| Container Apps, production | Web and API, each 0.5 vCPU and 1 GiB, always on, after free grants. Low: 5% active. High: 50% active | 22 to 46 |
| Scheduled job | Runs every 5 minutes, including document scanning | 2 to 8 |
| PostgreSQL, production | B1ms at 0.0215 an hour, plus 32 GB at 0.151 per GB | 20.5 |
| Staging | Containers asleep. Database stopped most of the time, or always on | 8 to 22 |
| Storage and transfer | 20 GB of files at 0.0219 per GB. First 100 GB out is free, then 0.12 to 0.181 per GB | 1 to 10 |
| Container Registry | Basic at 0.1666 a day | 5 |
| Logs and Key Vault | First 5 GB of logs free, then 3.36 per GB | 0 to 10 |
| Email * | Free or entry plan | 0 to 20 |
| SMS codes * | About 300 a month | 5 to 20 |
| Maps * | On request only | 0 to 10 |
| Domain and mailbox * | Yearly cost spread | 5 to 12 |
| **Total** | | **about 68 to 184** |

At UGX 3,600 [A9] that is roughly UGX 247,000 to 661,000. The business plan allows UGX 500,000 for hosting and tools, and the target is USD 150 (NFR-7). The top of the range exceeds both, so watch spending from the first month.

Moving the database up to B2s costs about USD 47 more a month (0.086 an hour).

**First ways to save:** stop staging between releases, keep images small, set log retention to 30 days. **First thing to pay more for:** a larger database when CPU credits run low.

Ask your tax adviser about withholding tax on payments to foreign software suppliers. [EY reports](https://www.ey.com/en_gl/technical/tax-alerts/uganda-issues-tax-amendment-acts-for-2026) that the 2026 changes brought software into the definition of royalties [L6].

## 11. Launch runbook

1. Launch gate in [MVP Scope](../business/06_KWELI_MVP_Scope.md) is met.
2. Domain, TLS and email authentication (SPF, DKIM, DMARC) work.
3. Production holds reference data only, and one administrator with MFA.
4. Restore and takedown rehearsals are recorded.
5. Alerts have been triggered on purpose and received.
6. Sitemap submitted, analytics consent checked.
7. Release on a weekday morning, and watch for two hours.
