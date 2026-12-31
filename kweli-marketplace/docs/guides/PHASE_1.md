# Phase 1 guide: the KWELI design and homepage

**Goal:** the website looks like KWELI and works on phones and computers. Listings are samples until Phases 4 and 5.

## Step 1. Save your Phase 0 work

**Folder:** `C:\dev\kweli-marketplace`. **PowerShell:**

```powershell
git status
```

**Expect:** `nothing to commit, working tree clean`. If it says `not a git repository`, do step 6 of `PHASE_0.md` first, so you can always go back.

## Step 2. Add the Phase 1 files

Stop the system with `Ctrl+C` in its window. Then, with the zip in your Downloads folder:

**Folder:** `C:\dev\kweli-marketplace`

```powershell
Expand-Archive "$HOME\Downloads\kweli-marketplace-phase-1.zip" -DestinationPath C:\dev -Force
Remove-Item frontend\src\app\page.tsx
git status --short
```

**Expect:** a list of changed and new files. Your `.env` is not in the zip, so it stays as it is.

**Why delete a file?** The homepage moved to `frontend/src/app/(public)/page.tsx`. Two homepages would clash.

## Step 3. Start

**Folder:** `C:\dev\kweli-marketplace`

```powershell
docker compose up --build --renew-anon-volumes
```

`--renew-anon-volumes` makes Docker use the new packages. It does not touch your database. You need it only when packages change.

| Open | Expect |
|---|---|
| http://localhost:3000 | The new homepage |
| http://localhost:3000/status | "API: ok" |
| http://localhost:3000/anything | "We could not find that page." |

## Step 4. Look around

- [ ] Press `F12`, then `Ctrl+Shift+M`, and choose a phone. Open the menu, follow a link, and check the menu closes.
- [ ] Press `Tab` from the top of the page. Each link shows a clear outline.
- [ ] Select **What this means** under a status. Press `Esc` to close it.
- [ ] Search for "Kira". The address shows `q=Kira`. Results come in Phase 5.
- [ ] Read How it works, Verification and Questions. Tell me anything that is not how you want KWELI to work.

## Step 5. Run the tests

**Second PowerShell window. Folder:** `C:\dev\kweli-marketplace`

```powershell
docker compose exec api pytest
docker compose exec web npm test -- --run
docker compose exec web npm run lint
docker compose exec web npm run typecheck
```

**Expect:** `4 passed`, then `24 passed`, then no errors from the last two.

## Step 6. Save it

```powershell
git add .
git commit -m "feat(web): add KWELI design system and homepage shell"
git push
```

## How it works

| Idea | Where to see it | In plain words |
|---|---|---|
| Component | `components/ui/button.tsx` | A function that returns a piece of the page. Write it once, use it everywhere |
| Props | `features/properties/PropertyCard.tsx` | A component's inputs, like arguments to a Python function |
| Folder is address | `app/(public)/about/page.tsx` | This file is the page `/about`. Brackets group files and do not appear in the address |
| Layout | `app/(public)/layout.tsx` | The header and footer placed around every public page |
| `"use client"` | `components/layout/MobileMenu.tsx` | This part runs in the browser because it reacts to taps. Everything else runs on the server, which keeps pages light |
| Design tokens | `app/globals.css` | Named colours, such as `green-900`. Change one here and it changes everywhere |

All paths start at `frontend/src/`.

**New packages:** Radix UI (accessible menus and pop-ups), Lucide (icons), class-variance-authority, clsx and tailwind-merge (button styles). For tests only: user-event and axe-core.

## If something goes wrong

| You see | Do this |
|---|---|
| `Module not found: Can't resolve 'radix-ui'` | Start again with `docker compose up --build --renew-anon-volumes` |
| `You cannot have two parallel pages that resolve to the same path` | Delete `frontend\src\app\page.tsx` |
| The old homepage | Press `Ctrl+F5` |
| A folder inside a folder, `kweli-marketplace\kweli-marketplace` | The zip went to the wrong place. Use the exact command in step 2 |
| "API: not reachable" on `/status` | Run `docker compose logs api` and read the last lines |

## Done when

- [ ] The homepage looks right to you on a phone and a computer
- [ ] All four commands in step 5 pass
- [ ] The code is committed and pushed
