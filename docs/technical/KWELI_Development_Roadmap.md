# KWELI Development Roadmap

**You approved the business requirements and the architecture on 30 December 2026 [C16].** We now work one phase at a time, and each phase ends with your check.

## How each phase will run

1. I explain what we are building and any new concept.
2. I give the code in small steps, each with its file path, command, working directory and expected output.
3. You run it. We fix problems together.
4. Tests pass, you check the acceptance criteria, you commit.
5. `docs/PROGRESS.md` and `docs/REQUIREMENTS_STATUS.md` are updated.

This document plans the phases. The code itself is delivered inside each phase.

**Starting folder:** commands run in PowerShell from `kweli-marketplace` unless stated. `docker compose exec api` runs a command inside the API container, so you need no Python setup on Windows.

**Size** is relative effort: S, M, L.

| Phase | Result you can see | Size | Requirements |
|---|---|---|---|
| 0 Foundation | Everything starts with one command | S | |
| 1 Brand and shell | KWELI homepage on screen | M | NFR-3, NFR-6 |
| 2 Database and API | Uganda's data served by the API | M | NFR-8 |
| 3 Accounts | People can register and log in | L | ACC, NOT-1, NOT-3 |
| 4 Properties | Listings can be created with photographs | L | PRP |
| 5 Search | Buyers can find listings | M | SRC, SEO-1, SEO-2 |
| 6 Seller area | Sellers work without help | M | SEL |
| 7 Verification | Badges are earned | L | VER, SEL-5, ADM-2, ADM-4 |
| 8 Enquiries and buyers | Introductions recorded. **Private beta possible** | M | ENQ, NOT-2, NOT-4 |
| 9 Money | Commission tracked to payment | L | MON |
| 10 Admin and reports | KWELI runs from one place | M | ADM |
| 11 Hardening | Evidence that it is safe and fast | M | NFR |
| 12 Launch | Live | M | SEO-3, NFR-2, NFR-5 |
| 13 Improve | Decisions from real use | Ongoing | |

---

## Phase 0: Project foundation

- **Objective:** a repository where database, API and web start together.
- **Features:** Git, folders, Docker, environment file, API and web placeholders, CI.
- **Files:** `docker-compose.yml`, `.env.example`, `.gitignore`, `.gitattributes`, `README.md`, `backend/Dockerfile`, `backend/pyproject.toml`, `backend/app/main.py`, `backend/app/core/config.py`, `frontend/` from the Next.js generator, `frontend/Dockerfile`, `.github/workflows/ci.yml`, `docs/`.
- **Code:** a FastAPI application with `/api/v1/health`, settings that fail clearly when a variable is missing, a web page that shows the API's status.
- **Dependencies:** Git, Docker Desktop with WSL 2, VS Code, Node.js LTS, a private GitHub repository.
- **Commands:**

```powershell
# any folder: install tools
winget install Git.Git OpenJS.NodeJS.LTS Docker.DockerDesktop Microsoft.VisualStudioCode
wsl --install

# the folder where you keep projects
git clone https://github.com/<your-account>/kweli-marketplace.git
cd kweli-marketplace

# kweli-marketplace
Copy-Item .env.example .env
docker compose up --build
```

- **Expected output:** five containers running. http://localhost:8000/api/v1/health shows `{"status":"ok"}`, and http://localhost:3000 shows "API: ok".
- **Tests:** `docker compose exec api pytest` passes the health test. CI is green.
- **Acceptance:** a fresh clone starts with the commands above. `git log -p` shows no secret.
- **Common problems:**
  - *Port already in use*: stop the other program, or change the left-hand port number.
  - *Docker daemon not running*: start Docker Desktop and wait for it to say Running.
  - *`exec ... no such file` in a Linux container*: Windows line endings. `.gitattributes` prevents it. Run `git add --renormalize .`.
  - *Changes do not reload*: move the repository into WSL.
- **Commit:** `chore: set up project foundation`

## Phase 1: Brand and frontend foundation

- **Objective:** KWELI looks like KWELI.
- **Features:** tokens, fonts, logo, header, footer, homepage shell, information pages, error pages.
- **Files:** `globals.css`, `layout.tsx`, `components/brand/*`, `components/layout/*`, `components/ui/*`, `(public)/page.tsx`, about, how-it-works, verification, faq, privacy, terms, contact.
- **Code:** design tokens, navigation with a phone menu, hero with search bar (not yet connected), sections with sample cards marked as samples.
- **Dependencies:** Phase 0. Tailwind, shadcn/ui, logo set [R10] or the temporary wordmark. Photographs you have rights to use.
- **Commands:**

```powershell
# kweli-marketplace/frontend
npx shadcn@latest init
npx shadcn@latest add button input dialog sheet select tabs table
npm run dev
npm test -- --run
```

- **Expected output:** the homepage in green and gold, matching the wireframe at 360 and 1280 px.
- **Tests:** component tests for the header menu and badges. axe finds no serious problem.
- **Acceptance:** you approve the look. Keyboard reaches everything. No gold text on light backgrounds.
- **Common problems:** *styles missing*: `globals.css` is not imported in `layout.tsx`. *"use client" error*: a component uses clicks or state without that first line. *Hydration warning*: server and browser rendered different text, often a date.
- **Commit:** `feat(web): add KWELI design system and homepage shell`

## Phase 2: Database and backend foundation

- **Objective:** a real database under version control, and an API that reads it.
- **Features:** SQLAlchemy, Alembic, first migrations, seeds, error format, request numbers, geography and reference endpoints.
- **Files:** `core/database.py`, `errors.py`, `middleware.py`, `dependencies.py`, `modules/geography/*`, all `models.py`, `migrations/versions/*`, `seeds/uganda.py`, `alembic.ini`.
- **Code:** models that match the tested schema, triggers and views as hand-written migration steps, `/health/ready`, `/locations`, `/reference`.
- **Dependencies:** Phase 0. Your approval of the database design.
- **Commands:**

```powershell
# kweli-marketplace
docker compose exec api alembic upgrade head
docker compose exec api python -m app.seeds.uganda
docker compose exec db psql -U kweli -d kweli -c "select count(*) from districts;"
docker compose exec api pytest
```

- **Expected output:** migrations listed without error, 136 districts, `/api/v1/locations?popular=true` returns 13 places.
- **Tests:** database rules (badge guard, append-only audit, status history), upgrade then downgrade.
- **Acceptance:** `alembic check` finds no difference between models and database. Swagger opens.
- **Common problems:** *connection refused*: inside Docker the host is `db`, not `localhost`. *Autogenerate wants to drop something*: a model is not imported in `migrations/env.py`. *Relation already exists*: development only, reset with `docker compose down -v`, **which deletes local data**.
- **Commit:** `feat(api): add database schema, seeds and reference endpoints`

## Phase 3: Authentication and user roles

- **Objective:** safe accounts.
- **Features:** ACC-1 to ACC-7, server-side role checks, notification queue with email and SMS.
- **Files:** `core/security.py`, `modules/identity/*`, `modules/notifications/*`, `jobs/*`, `seeds/create_admin.py`, `login`, `register`, `mfa` and the other account pages, `features/account/*`, `account/settings`.
- **Code:** Argon2id hashing, session cookie, CSRF check, limits, single-use tokens, MFA, permission dependency, email templates.
- **Dependencies:** Phase 2. `argon2-cffi`, `pyotp`, `cryptography`. `qrcode.react` for the picture that authenticator apps scan. No provider accounts yet, because Mailpit shows the emails.
- **Commands:**

```powershell
# kweli-marketplace
docker compose exec api python -m app.seeds.uganda
docker compose exec api python -m app.seeds.create_admin
docker compose exec api pytest tests/api/test_identity.py
```

- **Expected output:** register at `/register`, open the email at http://localhost:8025, follow the link, log in, see your name.
- **Tests:** stories US-08 and US-09, and the first rows of the role matrix.
- **Acceptance:** all criteria of US-08 and US-09. A test proves that every route declares its permission.
- **Common problems:** *logged out immediately*: `__Host-` cookies need HTTPS, so development uses a plain name set by `APP_ENV`. *403 csrf_failed*: `SITE_URL` does not match the address you opened. *MFA code refused*: the computer's clock is wrong.
- **Commit:** `feat(identity): add registration, sessions, roles and MFA`

## Phase 4: Property management

- **Objective:** create complete listings with photographs.
- **Features:** PRP-1 to PRP-7, PRP-9, PRP-10, seller profile basics (SEL-1), public detail page.
- **Files:** `core/storage.py`, `modules/properties/*`, `modules/sellers/*`, `features/properties/*`, `seller/listings/*`, `(public)/property/[slug]`.
- **Code:** drafts, status rules, upload links, photograph processing, encryption of title references, position offset, listing wizard, gallery.
- **Dependencies:** Phase 3. `azure-storage-blob`, `pillow`, Azurite.
- **Commands:**

```powershell
# kweli-marketplace
docker compose exec api alembic upgrade head
docker compose exec api python -m app.seeds.sample
docker compose exec api pytest tests/api/test_properties.py tests/unit/test_listing_rules.py
```

- **Expected output:** a seller completes the wizard and submits. Sample listings open at `/property/...`.
- **Tests:** US-13 to US-15, disguised upload, GPS removal, private fields absent from public answers.
- **Acceptance:** those stories pass. Exact coordinates appear nowhere in the public page source.
- **Common problems:** *upload blocked by CORS*: open the site at the address in `SITE_URL`, because the API allows only that one. *Phone photographs are sideways*: apply EXIF rotation before removing EXIF.
- **Commit:** `feat(properties): add listings, photographs and detail page`

## Phase 5: Search and discovery

- **Objective:** buyers find the right listing quickly.
- **Features:** SRC-1 to SRC-7, SEO-1, SEO-2.
- **Files:** `modules/search/*`, `features/search/*`, `(public)/properties`, `land`, `homes`, `locations/[slug]`, `sitemap.ts`, `robots.ts`.
- **Code:** filter query, sorting, paging, filters kept in the address, place pages, metadata, structured data. Homepage uses real data.
- **Dependencies:** Phase 4.
- **Commands:**

```powershell
# kweli-marketplace
docker compose exec api python -m app.seeds.sample --count 10000
docker compose exec api pytest tests/api/test_search.py
```

- **Expected output:** filters change the results and the address. The address works in a new window.
- **Tests:** US-01, US-02. Search stays under 300 ms with 10,000 invented listings.
- **Acceptance:** those stories pass, and `EXPLAIN` shows indexes in use.
- **Common problems:** *a new listing does not appear*: the 60-second cache was not refreshed on publication. *Slow search*: run `ANALYZE` after bulk loading. *Items repeat between pages*: the sort lacks the `id` tie-break.
- **Commit:** `feat(search): add search, filters, places and SEO`

## Phase 6: Seller dashboard

- **Objective:** a seller succeeds without calling KWELI.
- **Features:** SEL-1 to SEL-4, PRP-8.
- **Files:** `modules/sellers/*`, `seller/*`, `components/layout/DashboardShell.tsx`, `(public)/sellers/[slug]`.
- **Code:** registration by category, private documents, team, set-up list, listing table, expiry and renewal job.
- **Dependencies:** Phases 3 to 5.
- **Commands:**

```powershell
# kweli-marketplace
docker compose exec api python -m app.jobs.run_due
docker compose exec api pytest tests/api/test_sellers.py
```

- **Expected output:** set-up steps tick off as they are completed. The job prints what it did.
- **Tests:** US-11, US-12, US-15, team permissions.
- **Acceptance:** one real seller, watched silently, creates a listing without help.
- **Common problems:** *an agent sees colleagues' listings*: the ownership filter is missing from the repository query. *Expiry is off by a day*: calculate in UTC and display in local time.
- **Commit:** `feat(sellers): add seller area, team and renewal`

## Phase 7: Verification workflow

- **Objective:** badges that mean what they say.
- **Features:** VER-1 to VER-8, SEL-5, ADM-2, ADM-4.
- **Files:** `modules/verification/*`, `core/audit.py`, `admin/sellers`, `admin/listings/pending`, `admin/checks`, `admin/audit`, `partner/*`, `features/verification/*`.
- **Code:** checks, checklists, evidence, partner access, decisions, validity dates, public check record, approval, document scanning.
- **Dependencies:** Phases 4 and 6. Checklists reviewed by a lawyer [L7]. ClamAV image for the job.
- **Commands:**

```powershell
# kweli-marketplace
docker compose exec api pytest tests/api/test_verification.py tests/api/test_partner_access.py
```

- **Expected output:** a listing moves from submitted to published with its record. Awarding KWELI Verified yourself after doing a check is refused.
- **Tests:** US-03, US-18 to US-22.
- **Acceptance:** those stories pass. Revocation shows on the public page within one minute.
- **Common problems:** *a partner sees too much*: filter by assignment in the query, not on the page. *The badge stays after revocation*: page cache not refreshed.
- **Commit:** `feat(verification): add checks, badges, approval and audit`

*Note: publication needs a commission agreement (MON-5). Until Phase 9, the administrator waiver with a reason is used.*

## Phase 8: Buyer functionality

- **Objective:** turn interest into a recorded introduction.
- **Features:** ENQ-1 to ENQ-8, NOT-2, NOT-4.
- **Files:** `modules/enquiries/*`, `features/enquiries/*`, `account/*`, `seller/enquiries`, `admin/enquiries`.
- **Code:** form with trap field and limits, references, release of contacts on introduction, viewings, saved items, reports, follow-up dates.
- **Dependencies:** Phases 5 to 7. KWELI's WhatsApp number.
- **Commands:**

```powershell
# kweli-marketplace
docker compose exec api pytest tests/api/test_enquiries.py
# kweli-marketplace/tests/e2e
npx playwright test enquiry.spec.ts
```

- **Expected output:** an enquiry returns `KW-ENQ-...`, and emails appear in Mailpit.
- **Tests:** US-04 to US-07, US-16.
- **Acceptance:** those stories pass. A seller sees the buyer's contact only after introduction.
- **Common problems:** *duplicate enquiries*: apply the 24-hour rule in the database transaction. *Spam*: lower limits before adding a CAPTCHA.
- **Commit:** `feat(enquiries): add enquiries, viewings and buyer area`

**Decision point:** run the private beta now, or finish Phases 9 to 12 first. I recommend deploying to staging here and testing with 5 friendly sellers.

## Phase 9: Monetisation

- **Objective:** know what is owed and collect it.
- **Features:** MON-1 to MON-10.
- **Files:** `modules/monetisation/*` including `commission.py` and `providers/manual.py`, `admin/featured`, `admin/payments`, `admin/commissions`, `seller/featured`, `seller/payments`.
- **Code:** agreements, the tested calculation, transactions, part payments, invoices, promotion scheduling, publication rule.
- **Dependencies:** Phases 7 and 8. Agreement template from the lawyer [L8]. Invoice rules [L6].
- **Commands:**

```powershell
# kweli-marketplace
docker compose exec api pytest tests/unit/test_commission.py tests/api/test_monetisation.py
```

- **Expected output:** 3% of UGX 350,000,000 shows UGX 10,500,000 due. After UGX 4,000,000 is confirmed, UGX 6,500,000 remains.
- **Tests:** US-17, US-23, US-24.
- **Acceptance:** those stories pass, and totals match a hand calculation of 10 cases.
- **Common problems:** *a few shillings out*: a float was used instead of `Decimal`. *Wrong agreement chosen*: it must be the one in force on the introduction date.
- **Commit:** `feat(monetisation): add agreements, commissions and promotions`

## Phase 10: Administration and reporting

- **Objective:** run KWELI from one screen.
- **Features:** ADM-1, ADM-3, ADM-5 to ADM-7, ACC-8, ACC-9.
- **Files:** `modules/administration/*`, `admin/page.tsx`, `admin/users`, `admin/properties`, `admin/reports`, `admin/settings`.
- **Code:** queues, figures, reports from the `reporting` views, CSV export, suspension, settings, support.
- **Dependencies:** Phases 3 to 9.
- **Commands:**

```powershell
# kweli-marketplace
docker compose exec api pytest tests/api/test_admin.py
```

- **Expected output:** dashboard counts match the queues behind them.
- **Tests:** US-10, US-25. Figures compared with direct SQL.
- **Acceptance:** those stories pass. A CSV opens in Excel and Power BI.
- **Common problems:** *a cell beginning with `=` runs as a formula in Excel*: prefix it with an apostrophe on export. *Different totals*: drafts, spam or another currency were included.
- **Commit:** `feat(admin): add dashboard, users, reports and settings`

## Phase 11: Testing and security

- **Objective:** evidence, not hope.
- **Features:** all end-to-end journeys, role matrix, scans, load test, accessibility.
- **Files:** `tests/e2e/*`, k6 script, `docs/runbooks/*`.
- **Code:** fixes only. No new features.
- **Dependencies:** Phases 0 to 10.
- **Commands:**

```powershell
# kweli-marketplace/tests/e2e
npx playwright test
# kweli-marketplace
docker compose exec api pytest --cov=app
docker compose exec api pip-audit
```

- **Expected output:** all green, with a report for every scan.
- **Tests:** Testing Strategy, sections 1, 2 and 6.
- **Acceptance:** Security checklist complete, no high finding, NFR-1 and NFR-3 met.
- **Common problems:** *tests fail now and then*: wait for visible results, never for a fixed time. *Slow first page*: the hero image is too large.
- **Commit:** `test: complete end-to-end, security and performance checks`

## Phase 12: Deployment and launch

- **Objective:** a live site you can restore, watch and roll back.
- **Features:** staging, production, domain, TLS, backups, alerts, real email and SMS, analytics consent.
- **Files:** `infrastructure/azure/*`, `.github/workflows/deploy.yml`, `infrastructure/scripts/*`, runbooks.
- **Code:** Bicep, deployment workflow, backup and restore scripts.
- **Dependencies:** Phase 11, launch gate, Azure subscription, domain, legal answers.
- **Commands:**

```powershell
# kweli-marketplace
az login
az group create --name kweli-staging --location southafricanorth
az deployment group what-if --resource-group kweli-staging --template-file infrastructure/azure/main.bicep --parameters infrastructure/azure/staging.bicepparam
az deployment group create --resource-group kweli-staging --template-file infrastructure/azure/main.bicep --parameters infrastructure/azure/staging.bicepparam
```

- **Expected output:** `what-if` lists the resources before anything is created. The staging address asks for a login.
- **Tests:** end-to-end on staging, restore, rollback, takedown, alerts.
- **Acceptance:** every item in the MVP Acceptance Criteria is signed off by you.
- **Common problems:** *extension not allowed*: add `CITEXT` and `PG_TRGM` to the server parameter first. *Container cannot read a secret*: its identity lacks access to Key Vault. *Emails in spam*: SPF, DKIM or DMARC missing.
- **Commit:** `feat(infra): add Azure environments and deployment`, tag `v1.0.0`

**Creating Azure resources costs money, so I will ask for your go-ahead before that step.**

## Phase 13: Post-launch improvements

- **Objective:** improve what the evidence says matters.
- **Order [R]:** fix what blocks enquiries, saved-search alerts, guides and place pages, mobile-money payments, Power BI, then KWELI Motors.
- **Files, code and commands:** set per improvement, with the same rules as above.
- **Tests and acceptance:** each improvement states the measure it should move, and is reviewed after 30 days.
- **KWELI Motors:** starts as a separate module with its own PRD section, once C5's condition is met. The logo already prepares buyers for it.
- **Commit:** one feature per branch.
