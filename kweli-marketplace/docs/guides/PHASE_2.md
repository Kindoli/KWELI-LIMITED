# Phase 2 guide: the database

**Goal:** KWELI has its real database on your computer, and the API reads from it. The website looks the same as before.

## Step 1. Add the Phase 2 files

Stop the system with `Ctrl+C` in its window. With the zip in your Downloads folder:

**Folder:** `C:\dev\kweli-marketplace`. **PowerShell:**

```powershell
git status
Expand-Archive "$HOME\Downloads\kweli-marketplace-phase-2.zip" -DestinationPath C:\dev -Force
git status --short
```

**Expect:** `nothing to commit, working tree clean` first, then a list of changed and new files. If the first command lists changes, save them with step 6 of the Phase 1 guide before you unpack. Your `.env` stays as it is.

## Step 2. Start

```powershell
docker compose up --build
```

`--build` installs the new Python packages.

## Step 3. Create the tables and load the data

**Second PowerShell window. Folder:** `C:\dev\kweli-marketplace`

```powershell
docker compose exec api alembic upgrade head
docker compose exec api python -m app.seeds.uganda
docker compose exec api python -m app.seeds.sample
```

**Expect:**

```text
INFO  [alembic.runtime.migration] Running upgrade  -> 0001, Create the 49 tables, with their keys and rules.
INFO  [alembic.runtime.migration] Running upgrade 0001 -> 0002, Add indexes, triggers, the badge logic and the reporting views.
Uganda reference data is loaded.
Sample data is loaded.
```

The last command adds three invented listings, so you have something to look at. It refuses to run in production.

| Open | Expect |
|---|---|
| http://localhost:3000/status | "API: ok" and "Database: ok" |
| http://localhost:3000/api/v1/locations?popular=true | 13 places, from Bugolobi to Ntinda |
| http://localhost:8000/docs | Five endpoints. Open one, choose **Try it out**, then **Execute** |

## Step 4. Look inside with SQL

```powershell
docker compose exec db psql -U kweli -d kweli
```

Or connect pgAdmin: host `localhost`, port `5433`, database `kweli`, user `kweli`, and the password from your `.env`.

```sql
-- 136 districts
SELECT count(*) FROM districts;

-- The four statuses of each sample listing
SELECT p.reference, p.title, b.* FROM properties p JOIN v_property_badges b ON b.property_id = p.id;
```

Now let the villa's inspection expire, then run the second query again:

```sql
UPDATE verification_records SET valid_until = current_date - 1 WHERE check_type = 'inspection';
```

**Expect:** `independently_inspected` and `kweli_verified` both turn to false at once. No other work was needed. This is the rule that protects KWELI's name.

Try to change the audit log:

```sql
TRUNCATE audit_logs;
```

**Expect:** `ERROR:  audit_logs is append-only`. Leave psql with `\q`.

## Step 5. Run the tests

```powershell
docker compose exec api pytest
docker compose exec api alembic check
docker compose exec web npm test -- --run
```

**Expect:** `46 passed`, then `No new upgrade operations detected.`, then `26 passed`.

The tests use a separate database called `kweli_test`, so your own data is safe.

## Step 6. Save it

```powershell
git add .
git commit -m "feat(api): add database schema, seeds and reference endpoints"
git push
```

## Step 7. Check the places

These are the 27 places buyers can choose from. **Popular** ones are offered first.

| District | Popular | Also listed |
|---|---|---|
| Kampala | Kololo, Nakasero, Naguru, Bugolobi, Muyenga, Ntinda, Munyonyo | Buziga, Bukoto, Kisaasi, Makindye, Mbuya, Rubaga |
| Wakiso | Entebbe Town, Kira Town, Najjera, Namugongo, Lubowa | Kyaliwajjala, Nansana Town, Seguku, Kajjansi, Gayaza, Matugga, Bulenga |
| Mukono | Mukono Town | Seeta |

You know these markets better than I do. Tell me which places to add, remove or make popular.

## How it works

A request for `/api/v1/locations?popular=true` passes through these files in `backend/app/modules/geography/`:

| File | What it does | In plain words |
|---|---|---|
| `router.py` | Receives the request | `@router.get("/locations")` connects an address to a function |
| `schemas.py` | Checks what comes in and shapes what goes out | A Pydantic class. `popular=perhaps` is refused before any of our code runs |
| `service.py` | Holds the rules | For example, an unknown place is "not found" |
| `repository.py` | Asks the database | SQLAlchemy turns Python into SQL |
| `models.py` | Describes the tables | One class for each table, one line for each column |

| Idea | Where to see it | In plain words |
|---|---|---|
| Migration | `backend/migrations/versions/` | A numbered change to the database. Every computer applies the same ones in the same order. `sql/` holds the SQL itself |
| Dependency | `SessionDep` in `app/core/dependencies.py` | An endpoint asks for a database session, and FastAPI provides it |
| Transaction | `get_session` in `app/core/database.py` | Everything in one request is saved together, or not at all |
| Trigger | `migrations/sql/0002_rules_and_views.sql` | A rule PostgreSQL runs by itself, even if our code has a mistake |

**New packages:** SQLAlchemy (tables as Python classes), Alembic (migrations) and psycopg (the PostgreSQL connection).

## If something goes wrong

| You see | Do this |
|---|---|
| `No module named 'sqlalchemy'` or `alembic: executable file not found` | Start again with `docker compose up --build` |
| `relation "currencies" does not exist` | Run `docker compose exec api alembic upgrade head` first |
| "Database: not reachable" | Run `docker compose ps`. If `db` is not healthy, run `docker compose logs db` |
| `password authentication failed` | The database keeps its first password. Put that one back in `.env` |
| `Something went wrong on our side` | Copy its `request_id`, then run `docker compose logs api` and search for it |
| You want an empty database again | `docker compose down -v`, start, then repeat step 3. **This deletes all local data** |

## Done when

- [ ] `/status` says "API: ok" and "Database: ok"
- [ ] All commands in step 5 pass
- [ ] The badge disappears in step 4
- [ ] The code is committed and pushed
