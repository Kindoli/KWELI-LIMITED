# Development progress log

Newest first.

## Phase 5: search and discovery

**Status:** built and tested on Linux. Waiting for Eddie to run it on Windows.

**Built**
- Search by words, reference, type, place, price, land size, rooms, tenure, checks and amenities, with six orders and pages.
- Land, homes, luxury homes and place pages. The homepage shows real listings.
- Similar listings on each property page.
- Titles, descriptions, canonical links, sitemap, robots file and structured data.
- Up to 50,000 invented listings with one command, to test speed.

**Decisions made while building**

| Decision | Reason |
|---|---|
| Every filter is in the page address | A search can be shared, saved and reopened with Back |
| Only published listings appear in search. One under offer keeps its page | Buyers should not find what they can hardly buy |
| "Land for sale in Kira" is read as land, with the word Kira | People type the way they speak |
| A price filter compares one currency | There is no agreed exchange rate, and an old rate would mislead |
| Up to two paid listings stand first on page 1, labelled, in random order | Each seller who pays gets an equal chance |
| The search module reads other modules' tables | One query must join them. It never writes to them |
| Descriptions for search engines name no check | They can be shown long after a check expired |
| Public pages are not cached yet | Searches are fast enough, and a withdrawn listing disappears at once |

**Measured with 10,000 listings:** the API answered searches in 20 to 60 ms, and the first call in 240 ms. The target is 300 ms. The newest listings come straight from an index. For words, PostgreSQL chose to read the whole table at this size, in 3.5 ms, although an index is ready.

**Left for later**
- Saved searches and favourites: Phase 8.
- A picture for shared links, with price and place: Phase 10, before the testing phase.
- Introductions for places. They need someone who knows each area.

**Known points**
- Pillow has no corrected version yet (checked 2026-12-31), so the exception in the GitHub check stays.
- The explanation of land tenure on the Land page needs a lawyer's review before launch.
- The whole site still asks search engines not to list it. Remove this at launch.

## Phase 4: property management

**Status:** accepted. Ran on Eddie's Windows PC, confirmed on 2026-12-31.

**Built**
- "I want to buy" or "sell" at registration. Sellers go to a three-step set-up after login.
- Seller profiles for owners, landowners, agents, agencies and developers.
- A listing form in seven steps that saves a draft after each one, and says what is still missing.
- Photographs: several at once, progress and a new try for each file, order, cover and description. Hidden location data is removed.
- Private documents.
- My listings, with pause, under offer, sold, withdraw and history.
- An important change to an approved listing goes back to review, after the seller confirms.
- The public property page.

**Decisions made while building**

| Decision | Reason |
|---|---|
| Buy or sell is only a preference. Everyone keeps one account | A seller also buys. The right to sell comes from the seller profile |
| The map position is copied from Google Maps | No map key or cost yet. A map to click can come later |
| Buyers see a point 300 to 900 metres away, chosen once and stored | A new point for each visit could be averaged to find the real place |
| The address of a listing is fixed when it is first sent for review | Shared links keep working when the title changes |
| The price is compared with the last approved price | Many small rises cannot get past the 10% rule |
| Paused, under offer and expired listings follow the same rule as published ones | Otherwise pausing first would avoid the review |
| Photographs are saved in three sizes by the API, and the browser picks one | Saves mobile data, and needs no paid image service |

**Left for later**
- Search and similar listings: Phase 5. The homepage still shows its own six samples.
- Editing a seller profile, team members, the public seller page, view counts and expiry reminders: Phase 6.
- Review, publishing, virus scans and opening documents: Phase 7. Until then a new listing stays "In review", and documents say "Waiting for the virus scan".
- Enquiries: Phase 8.

**Known points**
- A paused property shows "not available" and asks search engines not to list it, but the page itself answers 200. Next.js pages cannot send 410. The API does.
- Pillow 13.0.0, which reads photographs, has a published weakness (CVE-2026-137940) with no corrected version yet. It is in a function KWELI never calls, and needs a kind of file KWELI refuses. The automatic check on GitHub skips only this entry. Look for a new version at the start of Phase 5.
- Files that were uploaded but never attached stay in `uploads`. The 24-hour deletion rule is set in Azure in Phase 12.

## Phase 3: accounts and login

**Status:** accepted. Ran on Eddie's Windows PC on 2026-12-30.

**Built**
- Register, confirm the email, log in, log out, reset or change a password, confirm a phone number, change details.
- Two-step login with an authenticator app, required for staff and partners.
- Roles checked by the API on every request. A test fails if an endpoint does not declare who may call it.
- A queue for emails and text messages, with new attempts after a failure.
- A command that creates or recovers an administrator.
- Protection against other websites, password guessing and repeated messages.

**Decisions made while building**

| Decision | Reason |
|---|---|
| Registering with a known email gives the same answer, and its owner gets an email | Nobody can test whether a person uses KWELI |
| Limits per address are higher than first planned. Limits per account stay strict | Mobile networks put many customers behind one address |
| Email settings use SMTP | Works with nearly every provider, so changing provider needs no new code |
| Links in emails open a page with a button | Some email apps open every link to scan it, which would use the link up |
| The secret in a link comes after `#` | Browsers never send that part to a server, so it cannot appear in a log |
| Account pages share the public page frame | Same header and footer, and no files had to move |
| A wrong setting no longer prints the other settings | The message could have shown the database password in a log |

**Left for later**
- The "buy or sell" choice at registration comes in Phase 4, with seller profiles.
- Linking earlier guest enquiries to a new account comes in Phase 8.
- Two-step login for buyers. It needs recovery codes first.

**Known points**
- Text messages appear in the API log. Real ones need an SMS provider, chosen before launch.
- Emails appear in Mailpit. Real ones need an email provider and the KWELI domain.
- Registration must stay private until the data protection registration [L3] is confirmed and a lawyer has approved the texts.

## Phase 2: database

**Status:** accepted. Ran on Eddie's Windows PC on 2026-12-30.

**Built**
- All 49 tables, with indexes, triggers, the badge logic and reporting views, as two migrations that can be undone.
- Python models for every table. A test proves they match the database exactly.
- Uganda reference data: 136 districts, 27 places, categories, amenities and settings.
- Endpoints: locations, one location, reference lists, and a database check shown on `/status`.
- One error format, and a number on every request that also appears in the log.
- Tests on real PostgreSQL, in a separate database that is rebuilt each time.

**Decisions made while building**

| Decision | Reason |
|---|---|
| Migrations run the approved SQL | It was already tested, and it can be read by anyone who knows SQL |
| Models describe columns, keys and indexes. Other rules live only in the migrations | Alembic cannot compare those rules, so a second copy would drift |
| A place's slug is unique everywhere, not only in its district | The page address `/locations/kira-town` holds no district |
| Seed commands add what is missing and never change existing rows | Running one again cannot undo a setting changed by staff |
| Sample data came forward from Phase 4 | The tests of the badge and commission rules need it |
| The request log leaves out everything after `?` | It can contain personal details |

**Known points**
- The homepage still shows its own six samples. It reads from the database from Phase 5.
- Eddie to review the list of places. Check the district list against UBOS before launch.
- `terms_version` and `privacy_version` say `draft` until a lawyer approves the texts.

## Phase 1: brand and website shell

**Status:** accepted. Eddie approved the look on 2026-12-30.

**Built**
- KWELI colours, fonts, logo artwork and browser icon.
- Header, phone menu, footer, buttons, pop-up window, property card and status labels.
- Homepage with search box, sample listings, popular places and the four verification statuses.
- About, How it works, Verification, Questions, Contact, Privacy and Terms.
- Holding pages for listings, search, log in and seller sign-up, plus "page not found" and error pages.
- The "API: ok" check moved from the homepage to `/status`.

**Decisions made while building**

| Decision | Reason |
|---|---|
| Fonts are stored in the project | Faster, and visitors' browsers contact no font company |
| Sample cards show an icon and a "Sample" label, not stock photographs | A stock photograph would look like a real property |
| The site asks search engines not to list it | It holds sample content. Remove this at launch |

**Known points**
- Logo artwork was traced from the supplied image. Replace it with the designer's original files when available [R10].
- Contact details and lawyer-approved Privacy and Terms are needed before launch.
- The search box opens the search page but does not search yet. That comes in Phase 5.

## Phase 0: project foundation

**Status:** accepted. Ran on Eddie's Windows PC on 2026-12-30.

**Built**
- One command starts the website, API, PostgreSQL, file storage and email viewer.
- API with a health endpoint, and settings that name any missing value.
- Website that shows whether the API is alive, and forwards `/api/v1` to it.
- Automatic checks on GitHub: style, types, tests, known vulnerabilities, and a full container start.

**Decisions made while building**

| Decision | Reason |
|---|---|
| TypeScript 6.0.3, not 7 | Next.js's lint rules do not support 7 yet |
| Requests are forwarded in `frontend/src/proxy.ts`, not `next.config.ts` | The API address is read when the site runs, so staging and production can use the same image |
| Database port 5433 on your computer | Avoids a clash with a PostgreSQL already installed |
| File changes are checked every second | Windows drives do not announce changes to containers |
| No empty folders for later phases | Each phase creates what it needs |

**Known points**
- Installing web packages prints "ERESOLVE overriding peer dependency". Some lint plugins have not declared support for ESLint 10. Linting was tested and works.
- The health endpoint does not check the database yet. That comes in Phase 2.
