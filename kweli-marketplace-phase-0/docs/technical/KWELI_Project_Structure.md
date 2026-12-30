# KWELI Project Structure

One repository, `kweli-marketplace`, holds the web application, the API, infrastructure and documents. A change that touches both sides is then one reviewed commit.

## Changes from the example in the brief

| Change | Why |
|---|---|
| Backend is grouped by **module** (`properties/`, `enquiries/`) rather than by type (`models/`, `schemas/`) | Everything about one feature sits together, and module boundaries are visible |
| No top-level `database/` folder | Alembic owns the schema. A second copy would drift. Seeds live with the API |
| Workflows are in `.github/workflows/` | GitHub only reads them there |
| Added `tests/e2e/` | End-to-end tests cover both applications |

## Tree

```text
kweli-marketplace/
├── .github/
│   ├── workflows/
│   │   ├── ci.yml                 # tests on every pull request
│   │   └── deploy.yml             # staging, then production after approval
│   └── pull_request_template.md
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx         # fonts, header, footer
│   │   │   ├── globals.css        # KWELI design tokens
│   │   │   ├── sitemap.ts  robots.ts  not-found.tsx  error.tsx
│   │   │   ├── (public)/          # home, properties, land, homes, locations, sellers, about,
│   │   │   │                      # how-it-works, verification, contact, faq, privacy, terms
│   │   │   ├── (auth)/            # login, register, verify-email, forgot-password, reset-password, mfa
│   │   │   ├── account/           # buyer dashboard
│   │   │   ├── seller/            # seller dashboard
│   │   │   ├── partner/           # assigned checks
│   │   │   └── admin/             # administrator dashboard
│   │   ├── components/
│   │   │   ├── ui/                # shadcn/ui components
│   │   │   ├── brand/             # Logo, Wordmark
│   │   │   └── layout/            # Header, Footer, DashboardShell
│   │   ├── features/              # one folder per module
│   │   │   ├── properties/        # PropertyCard, Gallery, FactList, ListingWizard, api.ts
│   │   │   ├── search/            # SearchBar, Filters, SortSelect, params.ts
│   │   │   ├── enquiries/         # EnquiryForm, ViewingForm, api.ts
│   │   │   ├── verification/      # BadgeRow, BadgeDialog, Checklist
│   │   │   ├── monetisation/      # AgreementForm, CommissionTable
│   │   │   └── account/           # LoginForm, RegisterForm, useCurrentUser.ts
│   │   ├── lib/
│   │   │   ├── api-client.ts      # single place that calls the API
│   │   │   ├── api-types.ts       # generated, never edited by hand
│   │   │   └── format.ts          # money, area, dates
│   │   └── test/setup.ts
│   ├── public/brand/              # logo files
│   ├── next.config.ts  tsconfig.json  package.json  vitest.config.ts  Dockerfile
├── backend/
│   ├── app/
│   │   ├── main.py                # creates the application, adds middleware and routers
│   │   ├── core/
│   │   │   ├── config.py          # settings from environment variables
│   │   │   ├── database.py        # engine and session
│   │   │   ├── security.py        # hashing, tokens, encryption
│   │   │   ├── dependencies.py    # current user, permissions, pagination
│   │   │   ├── errors.py          # one error format
│   │   │   ├── middleware.py      # request id, headers, CSRF, rate limits
│   │   │   ├── audit.py  storage.py
│   │   ├── modules/
│   │   │   ├── identity/          # each module contains:
│   │   │   │   ├── models.py      #   database tables
│   │   │   │   ├── schemas.py     #   input and output shapes
│   │   │   │   ├── repository.py  #   queries
│   │   │   │   ├── service.py     #   business rules
│   │   │   │   └── router.py      #   endpoints
│   │   │   ├── sellers/  geography/  properties/  search/  enquiries/
│   │   │   ├── verification/  monetisation/  administration/  notifications/
│   │   ├── jobs/
│   │   │   ├── run_due.py         # entry point for the scheduled job
│   │   │   └── tasks.py           # expiry, scans, retries, daily totals
│   │   └── seeds/
│   │       ├── uganda.py  sample.py  create_admin.py
│   ├── migrations/                # Alembic
│   │   ├── env.py
│   │   └── versions/
│   ├── tests/
│   │   ├── conftest.py            # test database and helpers
│   │   ├── unit/                  # commission and status rules
│   │   └── api/                   # one file per module
│   ├── pyproject.toml  uv.lock  alembic.ini  Dockerfile
├── tests/e2e/                     # Playwright journeys
├── infrastructure/
│   ├── azure/                     # main.bicep, staging.bicepparam, production.bicepparam
│   └── scripts/                   # backup.ps1, restore-test.ps1
├── docs/                          # this documentation set
│   ├── business/  technical/  runbooks/
│   ├── PROGRESS.md                # development progress log
│   └── REQUIREMENTS_STATUS.md     # completed and pending requirements
├── docker-compose.yml
├── .env.example                   # names only, never real values
├── .gitattributes                 # keeps Linux line endings on Windows
├── .gitignore
└── README.md
```

Folders are created in the phase that first needs them. Phase 0 does not create empty ones.

## What each folder is for

| Folder | Purpose | Work it supports | Talks to |
|---|---|---|---|
| `frontend/src/app` | Pages and addresses. Thin: load data, arrange components | Page building, SEO | `features`, `lib` |
| `frontend/src/components` | Pieces with no business meaning | Design system | Used everywhere |
| `frontend/src/features` | Pieces with business meaning | Feature work | API through `lib/api-client.ts` |
| `frontend/src/lib` | Shared helpers and generated types | Integration | API |
| `backend/app/core` | Things every module needs | Security, configuration | All modules |
| `backend/app/modules` | Business capabilities | Feature work | `core`, other modules' services |
| `backend/app/jobs` | Work done on a schedule | Operations | Module services |
| `backend/app/seeds` | Reference and sample data | Set-up | Module models |
| `backend/migrations` | Every schema change, in order | Database | PostgreSQL |
| `backend/tests`, `tests/e2e` | Automated checks | Quality | Everything |
| `infrastructure` | Azure described as code | DevOps | Azure, GitHub |
| `docs` | Decisions, designs, runbooks, progress | Everyone | |

## Following one feature through the files

*A buyer sends an enquiry:*

1. `features/enquiries/EnquiryForm.tsx` checks the fields and calls `features/enquiries/api.ts`.
2. `lib/api-client.ts` sends `POST /api/v1/enquiries`.
3. `modules/enquiries/router.py` receives it, and `schemas.py` validates it.
4. `modules/enquiries/service.py` confirms the listing is published through the properties service, creates the enquiry and queues notifications.
5. `modules/enquiries/repository.py` writes to the database, and a trigger records the status history.
6. The reference returns to the form.

## Conventions

- Python: `snake_case`, checked by Ruff and Mypy. TypeScript: `PascalCase` components, `camelCase` functions, checked by ESLint and the compiler.
- API and database fields share the same `snake_case` names, including in TypeScript, so nothing is translated.
- Branches: `feature/phase-4-property-images`. Commits: `feat(properties): add image upload`.
- `main` is always deployable. Changes arrive by pull request with CI green.
