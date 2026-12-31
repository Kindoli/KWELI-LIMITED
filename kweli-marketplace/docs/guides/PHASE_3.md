# Phase 3 guide: accounts and login

**Goal:** people can create an account, confirm their email, log in and manage their details. Staff need a second step.

## Step 1. Add the Phase 3 files

Stop the system with `Ctrl+C` in its window. With the zip in your Downloads folder:

**Folder:** `C:\dev\kweli-marketplace`. **PowerShell:**

```powershell
git status
Expand-Archive "$HOME\Downloads\kweli-marketplace-phase-3.zip" -DestinationPath C:\dev -Force
git status --short
```

**Expect:** `nothing to commit, working tree clean` first, then a list of changed and new files. If the first command lists changes, save them with step 6 of the Phase 2 guide before you unpack.

## Step 2. Add one secret to `.env`

The API uses this key to protect codes and two-step login. Run this once. It makes a random key and adds it to your `.env`:

```powershell
$bytes = New-Object byte[] 32
[System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
Add-Content .env "`nFIELD_ENCRYPTION_KEY=$([Convert]::ToBase64String($bytes))"
Select-String FIELD_ENCRYPTION_KEY .env
```

**Expect:** one line, ending in a long random value. Never share it or put it on GitHub. Git already ignores `.env`.

## Step 3. Start

```powershell
docker compose up --build --renew-anon-volumes
```

`--build` installs the new Python packages. `--renew-anon-volumes` does the same for the website. Your database is not touched.

**Second PowerShell window. Folder:** `C:\dev\kweli-marketplace`

```powershell
docker compose exec api python -m app.seeds.uganda
```

**Expect:** `Uganda reference data is loaded.` This adds one new setting, the daily limit for text messages. There are no new tables in this phase.

## Step 4. Try it as a buyer

Use an invented address such as `amina@example.com`. Nothing leaves your computer.

| Do this | Expect |
|---|---|
| Open http://localhost:3000/register and press **Create account** with nothing filled in | A message beside each missing acceptance |
| Fill it in with the password `password1234` | "This password is too common" |
| Use three or four unrelated words instead | "Check your email" |
| Open http://localhost:8025, open the email, follow its link and press **Confirm my email** | "Your email address is confirmed." |
| Log in | "Hello," and your name. The menu now says **My account** |
| **Settings**, then **Phone**: enter `+256700000000` and press **Send me a code** | A box for the code |
| Run `docker compose logs api --since 5m` and look for "is your KWELI code" | The 6 digits. Type them in, and the number is confirmed |
| Log out, choose **I forgot my password**, then use the new email in Mailpit | You choose a new password and are logged out everywhere |
| Log in with a wrong password | "Email or password is not correct." It never says which |

## Step 5. Create the administrator

```powershell
docker compose exec api python -m app.seeds.create_admin
```

It asks for an email, a name and a password. Nothing appears while you type the password. Then:

1. Log in at http://localhost:3000/login with that account.
2. Press **Start set-up** and scan the picture with Microsoft Authenticator or Google Authenticator on your phone.
3. Type the 6 digits.

**Expect:** "Hello," and your name. Before step 3, try opening http://localhost:3000/account. You are sent back, because staff cannot skip the second step.

If you ever lose the phone, run the same command with the same email. It sets a new password and lets you set up a new phone. The audit log records it.

There are no administrator screens yet. They arrive with the features they manage.

## Step 6. Run the tests

```powershell
docker compose exec api pytest
docker compose exec web npm test -- --run
```

**Expect:** `119 passed`, then `51 passed`.

## Step 7. Save it

```powershell
git status
git add .
git commit -m "feat(identity): add registration, sessions, roles and MFA"
git push
```

Check that `.env` is **not** in the list from `git status`.

## How it works

Logging in passes through these files:

| File | What it does | In plain words |
|---|---|---|
| `frontend/src/features/account/LoginForm.tsx` | The form | A React component. `useForm` handles what every form shares, such as messages and the busy button |
| `frontend/src/lib/api-client.ts` | Sends the request | The only place where the browser calls the API |
| `frontend/src/proxy.ts` | Passes it to the private API | Adds the visitor's address, so guessing can be limited |
| `backend/app/modules/identity/router.py` | Receives it and sets the cookie | One function for each address |
| `backend/app/modules/identity/service.py` | Decides | Checks limits, password and status, then starts a session |
| `backend/app/core/security.py` | Hashing and encryption | A password is stored as a scramble that cannot be reversed |

| Idea | Where to see it | In plain words |
|---|---|---|
| Session cookie | `_set_cookie` in `router.py` | A random value that the browser sends back each time. Scripts cannot read it. The database holds only its hash, and logging out ends it at once |
| Dependency as a guard | `SignedIn` and `require_role` in `app/core/dependencies.py` | An endpoint that asks for `SignedIn` cannot run without a logged-in person. A test fails if an endpoint forgets to say who may call it |
| Generic type | `send<LoginResult>(...)` | Tells TypeScript what the answer looks like, so a wrong field name is caught before you run it |
| Generated types | `frontend/src/lib/api-types.ts` | Written from the API itself by `npm run api-types`. Never edit it |
| Server component | `frontend/src/app/account/page.tsx` | Prepared on the server, so a private page is never sent to someone who is logged out |
| Background task | `background.add_task(send_queued)` | The answer goes out first, then the email. If sending fails, `python -m app.jobs.run_due` tries again later. In Azure a timer runs it |

**New packages:** argon2-cffi (password hashing), pyotp (two-step codes), cryptography (encryption), email-validator, and qrcode.react (the picture to scan).

## If something goes wrong

| You see | Do this |
|---|---|
| `Add FIELD_ENCRYPTION_KEY to .env` | Do step 2 in the project folder, then start again |
| `No module named 'argon2'` | Start again with `docker compose up --build` |
| `Can't resolve 'qrcode.react'` | Start again with `docker compose up --build --renew-anon-volumes` |
| "This request did not come from the KWELI website" | Open http://localhost:3000, not `127.0.0.1`. The address must match `SITE_URL` in `.env` |
| "Too many attempts" | Wait 15 minutes, or an hour for messages. On your own computer you can clear the counters: `docker compose exec db psql -U kweli -d kweli -c "DELETE FROM rate_limit_counters"` |
| No email in Mailpit | Run `docker compose exec api python -m app.jobs.run_due`, then `docker compose logs api` |
| "That code is not correct" for a code from your phone | The clock of the phone or the computer is wrong. Turn on automatic time, then run `wsl --shutdown` and restart Docker Desktop |
| Two-step login stopped working after `.env` changed | The old key is gone. Run step 5 again for that account |

## Before real people register

Keep this version on your own computer. Do not open registration to the public until a lawyer has approved the terms and privacy notice and advised on registration under Uganda's data protection law.

## Done when

- [ ] You registered, confirmed the email and logged in
- [ ] You confirmed a phone number and reset a password
- [ ] The administrator needs a code from your phone
- [ ] Both test commands pass
- [ ] The code is committed and pushed, without `.env`
