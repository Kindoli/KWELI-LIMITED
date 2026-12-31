# Phase 4 guide: selling a property

**Goal:** people choose to buy or sell when they register. A seller sets up a profile, writes a listing with photographs and private documents, and sends it for review. Every published listing has its own page.

Publishing needs a reviewer, and the reviewer's screens come in Phase 7. So your own listing will stop at "In review". To try a published one, you will use an invented seller.

## Step 1. Add the Phase 4 files

Stop the system with `Ctrl+C` in its window. With the zip in your Downloads folder:

**Folder:** `C:\dev\kweli-marketplace`. **PowerShell:**

```powershell
git status
Expand-Archive "$HOME\Downloads\kweli-marketplace-phase-4.zip" -DestinationPath C:\dev -Force
git status --short
```

**Expect:** `nothing to commit, working tree clean` first, then a list of changed and new files. If the first command lists changes, save them with step 7 of the Phase 3 guide before you unpack.

## Step 2. Start

```powershell
docker compose up --build --renew-anon-volumes
```

There is nothing new to add to `.env`.

**Second PowerShell window. Folder:** `C:\dev\kweli-marketplace`

```powershell
docker compose exec api alembic upgrade head
docker compose exec api python -m app.seeds.uganda
docker compose exec api python -m app.seeds.sample
```

**Expect:**

- `Running upgrade 0002 -> 0003`. It adds two columns and changes no existing data.
- `Uganda reference data is loaded.`
- The last command ends with `Log in as the sample seller: seller@example.com, password ...`. **Copy the password.** It is new each time you run the command.

## Step 3. Become a seller

Use an invented address. Nothing leaves your computer.

| Do this | Expect |
|---|---|
| Log out, then press **List your property** at the top of http://localhost:3000 | The registration form, with **Sell land or a home** chosen |
| Create the account and log in | "Set up selling", with three steps |
| Open the email at http://localhost:8025, confirm it, then return to http://localhost:3000/seller | Step 1 says "Done." |
| Enter `+256700000001`, press **Send me a code**, then run `docker compose logs api --since 5m` | The 6 digits, beside "is your KWELI code" |
| Create the seller profile as **Landowner** | "Add a property" |
| Choose **Agency** instead, before you save | One more question, the registration number |

## Step 4. Write a listing

Have five photographs ready, each at least 1200 pixels wide. Photographs from a phone are fine.

| Step | Try this | Expect |
|---|---|---|
| Type | Choose a type of land | The next step asks no questions about bedrooms |
| Facts | Leave now, then open http://localhost:3000/seller/listings | Your draft is there |
| Location | In Google Maps, right-click a place in Uganda and press the two numbers to copy them. Paste them into **Map position** | It saves. A place outside Uganda is refused |
| Price | Type `180,000,000` | The commas are accepted |
| Photographs | Choose all five at once, then a very small picture | Progress for each. The small one is refused with a reason, and the others stay |
| Ownership and documents | Answer **Yes** and **No** to each question | Only the questions that apply appear |
| Review | Open it before everything is filled in | A list of what is missing. Each line opens the right step |
| Review | Finish, confirm the declaration and send | "In review", and the form is locked |

## Step 5. Manage a published listing

Log out, and log in as `seller@example.com` with the password from step 2. Open **Sample: 25 decimals in Kira**.

| Do this | Expect |
|---|---|
| **See the public page** | Photographs, price, facts, checks and an approximate position. No address and no title reference |
| **Pause**, then open the same public page again | "This property is not available at the moment." |
| **Publish again** | The page is back |
| In **Price**, change `180,000,000` to `185,000,000` and save | "Saved." The change is small |
| Change it to `250,000,000` and save | A warning that the listing must be reviewed again. Nothing has changed yet |
| **Save and send for review** | "In review". Under **History** you see the reason |

The second sample listing stays published, so you can try **Mark as under offer** there.

## Step 6. Run the tests

```powershell
docker compose exec api pytest
docker compose exec web npm test -- --run
```

**Expect:** `208 passed`, then `82 passed`.

## Step 7. Save it

```powershell
git status
git add .
git commit -m "feat(properties): add listings, photographs and detail page"
git push
```

Check that `.env` is **not** in the list from `git status`.

## How it works

A photograph passes through these files:

| File | What it does | In plain words |
|---|---|---|
| `frontend/src/features/listings/PhotosStep.tsx` | The page | Shows the photographs and the buttons |
| `frontend/src/lib/upload.ts` | Sends the file | Asks the API for a link that works once for 10 minutes, then sends the file straight to storage |
| `backend/app/modules/uploads/service.py` | Gives the link and collects the file | The name contains the person's id, so nobody can use another person's file |
| `backend/app/core/photos.py` | Makes safe copies | Opens the picture, turns it upright and saves three new sizes. The hidden location from the phone is left behind |
| `backend/app/modules/properties/files.py` | Attaches it | Checks who owns the listing and how many photographs it has |

| Idea | Where to see it | In plain words |
|---|---|---|
| Rules without a database | `backend/app/modules/properties/rules.py` | Which status may follow which, and what is missing. Short functions that are easy to read and test |
| Partial update | `_apply` in `properties/service.py` | `PATCH` sends only the fields of one step. Pydantic remembers which fields were sent, so the others stay as they are |
| Two answers for one listing | `PropertyDetail` and `PropertyPrivate` in `properties/schemas.py` | The public answer has no field for the address or title reference, so it cannot leak them by mistake |
| State | `useState` in `OwnershipStep.tsx` | React remembers your answer and draws the page again, so the next question appears at once |
| Custom hook | `use-listing-form.ts` | A function that several components share. Here, "save this step, then go on" |
| Server and client components | `app/seller/listings/[id]/page.tsx` | The page is prepared on the server with your listing. Only the forms run in the browser |
| Folder name as address | `app/(public)/property/[slug]` | The part in square brackets is the listing's name from the address |

**New packages:** azure-storage-blob (file storage) and pillow (pictures), both in the API. The website has none.

## If something goes wrong

| You see | Do this |
|---|---|
| `No module named 'azure'` or `'PIL'` | Start again with `docker compose up --build` |
| `column users.wants_to_sell does not exist` | Run `docker compose exec api alembic upgrade head` |
| "The upload stopped" for every file | Open http://localhost:3000, not `127.0.0.1`, because storage accepts files only from the address in `SITE_URL`. Then check with `docker compose ps` that `storage` is running |
| Photographs do not appear | Open the site on the same computer. Local storage cannot be reached from your phone |
| "This photograph is too small" | It must be 1200 pixels wide. WhatsApp often makes pictures smaller, so use the original |
| "Use one of these kinds of file" for an iPhone picture | It is a HEIC file. On the phone, choose **Settings, Camera, Formats, Most Compatible** |
| Port 10000 is already in use | Another program uses it, perhaps another Azurite. Stop that one |
| The sample seller's password does not work | Run the sample command again and use the new one |

## Your decision before Phase 5

None is needed. Tell me what you would change in the listing form. You know what Ugandan sellers have at hand and what they will not want to type.

## Done when

- [ ] You registered as a seller and created a profile
- [ ] You sent a listing with photographs for review
- [ ] You paused and published the sample listing, and changed its price
- [ ] Both test commands pass
- [ ] The code is committed and pushed, without `.env`
