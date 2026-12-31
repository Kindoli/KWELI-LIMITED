# Phase 5 guide: search and discovery

**Goal:** buyers find the right listing quickly. They can search, filter, sort and share a result, browse by place, and see real listings on the homepage. Search engines get clean addresses, a list of pages and structured facts.

## Step 1. Add the Phase 5 files

Stop the system with `Ctrl+C` in its window. With the zip in your Downloads folder:

**Folder:** `C:\dev\kweli-marketplace`. **PowerShell:**

```powershell
git status
Expand-Archive "$HOME\Downloads\kweli-marketplace-phase-5.zip" -DestinationPath C:\dev -Force
git status --short
```

**Expect:** `nothing to commit, working tree clean` first, then a list of changed and new files. If the first command lists changes, save them with step 7 of the Phase 4 guide before you unpack.

## Step 2. Start, and add 10,000 invented listings

```powershell
docker compose up --build --renew-anon-volumes
```

This phase does not change the database structure, and there is nothing new for `.env`.

**Second PowerShell window. Folder:** `C:\dev\kweli-marketplace`

```powershell
docker compose exec api python -m app.seeds.sample --count 10000
```

**Expect:** within about a minute, `10000 extra listings are ready.` and a new password for the sample seller. They carry the word "Sample" and have a drawing in place of a photograph. Your own listings are not touched.

To remove them at any time, run the same command with `--count 0`.

## Step 3. Search

Open http://localhost:3000.

| Do this | Expect |
|---|---|
| Look at the homepage | One "Featured" villa, six recent listings, and popular places with a number |
| Choose **Homes**, type `Entebbe` and press **Search** | Only homes in Entebbe. Your words and "Homes" stand above the results |
| Press **Homes ×** | Land appears too, and the address at the top of the browser changes |
| Open **Land** in the menu. Choose **Kira Town**, type `200,000,000` as the highest price and press **Show properties** | Only land in Kira up to that price |
| Copy the address and open it in a private window | The same search, without logging in |
| Sort by **Price, lowest first**, then press **Next** | The order holds from page to page |
| Press Back in the browser | The page before, with the filters filled in |
| Type `zzzz` as the words | "No properties match.", with a button that removes the last filter |
| Search for `KW-P-000002` | One listing. A reference finds its property |
| Make the window as narrow as a phone | The filters fold behind one button that shows how many are active |

## Step 4. Browse

| Open | Expect |
|---|---|
| **Kira Town** under "Popular places" on the homepage | A page for the place, with its listings and nearby places |
| http://localhost:3000/homes/luxury | The sample villa. Staff will choose luxury homes in Phase 7 |
| Any listing | "Similar properties" at the bottom: same kind, same district, price within 30% |
| http://localhost:3000/sitemap.xml | The list of pages for search engines |
| http://localhost:3000/robots.txt | What search engines should leave alone |

**Please read** "How land is held in Uganda" at the top of the Land page. It is general information that I wrote. A Ugandan lawyer should confirm it before launch.

## Step 5. Run the tests

```powershell
docker compose exec api pytest
docker compose exec web npm test -- --run
```

**Expect:** `277 passed`, then `92 passed`.

## Step 6. Save it

```powershell
git status
git add .
git commit -m "feat(search): add search, filters, places and SEO"
git push
```

Check that `.env` is **not** in the list from `git status`.

## How it works

One search passes through these files:

| File | What it does | In plain words |
|---|---|---|
| `frontend/src/features/search/SearchFilters.tsx` | The form | Turns your choices into a page address |
| `frontend/src/features/search/filters.ts` | Reads and writes the address | Drops what makes no sense, and turns acres and decimals into square metres |
| `frontend/src/features/search/SearchResults.tsx` | The results | Asks the API and draws the cards. Land, homes, luxury and place pages all use it |
| `backend/app/modules/search/schemas.py` | Checks the question | Pydantic refuses an unknown filter or a wrong number |
| `backend/app/modules/search/words.py` | Understands the words | "land for sale in Kira" becomes land, with the word Kira |
| `backend/app/modules/search/repository.py` | Asks the database | Adds one condition for each filter |

| Idea | Where to see it | In plain words |
|---|---|---|
| The address is the memory | `toAddress` in `filters.ts` | No filter is hidden in the browser, so sharing, refreshing and Back all work |
| Transition | `useTransition` in `SearchFilters.tsx` | React keeps the old results on screen until the new ones are ready |
| Query model | `SearchQuery` in `search/schemas.py` | FastAPI collects everything after `?` into one checked object |
| Full-text search | `search_vector` in the database | PostgreSQL keeps a list of words for each listing. A match in the title counts most |
| Metadata | `generateMetadata` in each page | The title and description that a search engine shows |
| Structured data | `components/layout/JsonLd.tsx` | The same facts as the page, written for machines |

**New packages:** none.

## If something goes wrong

| You see | Do this |
|---|---|
| The homepage has no listings | Run the command in step 2 |
| The Featured section is missing | The sample villa is missing or no longer published. If you changed it in Phase 4, that is expected |
| "Something went wrong" on every search | Run `docker compose logs api --since 5m`, and check that the build in step 2 finished |
| "Too many requests" | You searched more than 120 times in a minute. Wait a minute |
| A listing in US dollars disappears | A price filter compares one currency only. Choose USD to see it |
| Pages feel slow the first time | The development website prepares each page on its first visit. The second visit is fast |

## Your decision before Phase 6

None is needed. Tell me which filters Ugandan buyers would miss, and which they would never use.

## Done when

- [ ] A search with filters works, and its address opens the same results in a private window
- [ ] A place page and a similar listing open
- [ ] Both test commands pass
- [ ] The code is committed and pushed, without `.env`
