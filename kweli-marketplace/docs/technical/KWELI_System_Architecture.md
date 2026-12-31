# KWELI System Architecture

Implements the [PRD](../business/04_KWELI_PRD.md). Stack and modular monolith are confirmed [C12, C13]. Choices marked [R] await approval.

## 1. Overview

KWELI is two applications and one database:

- **Web**: a Next.js application that produces the pages.
- **API**: one FastAPI application, divided into modules, that holds every business rule.
- **PostgreSQL**: all structured data, search, and the message queue.
- **Blob Storage**: photographs and private documents.
- **Scheduled job**: the API's own code, run every five minutes for expiry, scans, retries and daily totals.

```mermaid
flowchart TB
  U[Visitors, sellers, staff, partners] -->|HTTPS| W
  subgraph AZ[Azure Container Apps]
    W[Web: Next.js<br/>public]
    A[API: FastAPI<br/>internal only]
    J[Job: every 5 minutes]
  end
  W -->|/api/v1 forwarded| A
  A --> P[(PostgreSQL)]
  J --> P
  A --> B1[(Blob: public images)]
  A --> B2[(Blob: private documents)]
  J --> B2
  U -->|short-lived upload link| B2
  U -->|optimised images| B1
  A --> M[Email provider]
  A --> S[SMS provider]
  U -->|only when map opened| G[Google Maps]
  P -->|reporting views, read only| BI[Power BI, later]
  A --> L[Logs and alerts]
```

### Why this shape

| Choice | Reason | Alternative rejected |
|---|---|---|
| One API, internal modules | One thing to deploy and debug | Microservices: cost and complexity with no benefit at this size |
| Next.js for pages | Search engines and slow phones receive finished HTML | A browser-only app: poor for search |
| All rules in the API | One place to secure and test, and mobile apps can reuse it | Rules in Next.js too: they drift apart |
| PostgreSQL full-text search | Good for tens of thousands of listings at no extra cost | A search service: another bill |
| Queue in PostgreSQL | No broker to run | Redis or Service Bus |
| API not reachable from the internet | Smaller attack surface, and one domain keeps cookies simple | A separate public API address |

## 2. Frontend

**Concepts you will meet**

- *Server Component*: a React component that runs on the server and sends HTML. The default here, used for listings and public pages.
- *Client Component*: runs in the browser and can react to clicks. Used only for forms, filters, the gallery and dashboards. Its file starts with `"use client"`.
- *TypeScript*: JavaScript with declared types. It catches errors before the code runs, much as Pydantic does in Python.

| Area | Approach |
|---|---|
| Routing | App Router, grouped as public, account, seller, partner and admin |
| Data for public pages | Fetched on the server for each visit. Add a 60-second cache, refreshed when a listing changes, if traffic needs it |
| Data for dashboards | Fetched in the browser with TanStack Query, never cached publicly |
| API types | Generated from the API's OpenAPI file, so web and API cannot disagree silently |
| Forms | React Hook Form with Zod for quick feedback. The API validates again and has the final word |
| Search state | Kept in the page address, so results can be shared and saved |
| Styling | Tailwind with KWELI design tokens, shadcn/ui components copied into the repository |

Hiding a button is a courtesy, not security. The API decides every permission.

## 3. Backend

Each request passes through four layers:

```mermaid
flowchart LR
  R[Router<br/>HTTP and validation] --> D[Dependencies<br/>session, role, CSRF] --> S[Service<br/>business rules] --> Q[Repository<br/>database queries] --> DB[(PostgreSQL)]
```

*FastAPI in one paragraph:* a function with a decorator such as `@router.get("/properties")` becomes an endpoint. Pydantic models describe the input and output. FastAPI rejects bad input and writes the Swagger page from the same models. A *dependency* is a function that runs first, for example to load the current user.

### Modules

| Module | Owns | Main requirements |
|---|---|---|
| identity | Users, roles, sessions, tokens, consent | ACC |
| sellers | Profiles, members, seller documents | SEL |
| geography | Countries to locations | SRC-5, NFR-8 |
| properties | Listings, images, documents, amenities, status | PRP |
| search | Queries, saved searches, favourites | SRC, ENQ-5, ENQ-6 |
| enquiries | Enquiries, viewings, listing reports | ENQ |
| verification | Seller and property checks, partners, badges | VER, SEL-5 |
| monetisation | Agreements, transactions, commissions, featured, payments, invoices | MON |
| administration | Dashboard, reports, audit, settings, support | ADM |
| notifications | Queue, email, SMS, in-app | NOT |

**Module rule:** a module may call another module's *service*, never its tables or repositories. That keeps a later split possible. One exception: `search` reads other modules' tables, because a search must join them in one query. It never writes to them.

**Transactions:** one request is one database transaction. The API sets the acting user and reason at its start, so history triggers record them.

## 4. Database

49 tables in seven groups, described in [Database Design](KWELI_Database_Design.md). The application connects with a role that cannot change the structure. Migrations use a separate role.

## 5. Authentication and authorisation

**Recommendation: server-side sessions [R5].** After login the browser holds one random value in a cookie named `__Host-kweli_session` (`Secure`, `HttpOnly`, `SameSite=Lax`). The database holds only its hash.

Compared with JWTs, a session can be ended instantly on suspension or password reset, and there is no token for a malicious script to steal. The cost is one indexed lookup per request.

`POST /auth/refresh` replaces the session value and extends it, so the endpoint in your brief remains and stays useful to a future mobile app.

| Session | Idle limit | Absolute limit |
|---|---|---|
| Buyer, seller | 7 days | 30 days |
| Staff, partner | 30 minutes | 12 hours |

```mermaid
sequenceDiagram
  actor U as User
  participant W as Web
  participant A as API
  participant D as Database
  U->>W: Email and password
  W->>A: POST /auth/login
  A->>D: Load user, check attempts
  A->>A: Verify Argon2id hash
  alt Staff or partner
    A-->>U: MFA code needed
    U->>A: POST /auth/mfa/verify
  end
  A->>D: Store hash of new session value
  A-->>U: Set secure cookie
  U->>A: Later request with cookie
  A->>D: Session valid? Roles?
  A-->>U: Data, or 401 / 403
```

**Two questions are asked every time:** *Does this role have the permission?* and *Does this record belong to this user?* The second stops a seller opening another seller's enquiry by changing the address. Records that belong to someone else return 404, so their existence is not revealed.

### Permission summary

| Action | Buyer | Seller | Partner | Reviewer | Finance | Admin |
|---|---|---|---|---|---|---|
| Enquire, save | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Manage own listings | | ✓ | | | | |
| See private property documents | | Own | Assigned | ✓ | | ✓ |
| Record a check | | | Assigned | ✓ | | ✓ |
| Approve KWELI Verified | | | | If not involved | | If not involved |
| Publish or reject | | | | ✓ | | ✓ |
| Agreements, payments, commissions | | View own | | | ✓ | ✓ |
| Users, roles, settings, audit | | | | | | ✓ |

## 6. Files

| Container | Contents | Access |
|---|---|---|
| `public-images` | Processed photographs | Public read |
| `private-docs` | Identity, title, evidence, signed agreements | None public. 5-minute link after a permission check, and every opening is logged |
| `uploads` | Files just received | Write-only link, emptied after 24 hours |

1. The browser asks `POST /uploads` for a link, stating type and size.
2. It uploads straight to `uploads`, so large files never pass through the API.
3. It calls the owning endpoint with the returned key.
4. The API checks the real file type and size. Photographs are re-encoded at three sizes, which removes hidden GPS data. Documents move to `private-docs` as *pending*. A photograph of a draft is already in `public-images`, under a random name that nobody can guess, and is deleted with the draft.
5. From Phase 7, the job scans documents with ClamAV. Staff cannot open a document until it is clean.

## 7. Notifications

A service writes a row to `notifications` in the same transaction as the event, so a message is never lost or sent for something that failed. The API tries to send immediately afterwards. The job retries failures after 1, 5, 30 and 120 minutes, then alerts staff. Providers sit behind a small interface, so changing one is a single file.

## 8. Search

Published listings are filtered by indexed columns and ranked by full-text relevance, with trigram matching for misspellings. Pages use a page number up to 50 pages, enough for people and safe for the database. Reconsider when typical searches exceed 300 ms with good indexes.

Order: relevance or the chosen sort. Up to two labelled featured listings may appear above the results, only when they match the filters.

## 9. Payments

The MVP records payments by hand. A `PaymentProvider` interface with `create`, `verify` and `handle_callback` has one implementation, `manual`. Adding mobile money means adding one more, using the existing `payment_records.provider` and `provider_reference` columns. A gateway payment counts only after KWELI's server verifies it with the provider. The browser's word is never enough.

## 10. Analytics and reporting

Listing views are counted in KWELI's database with a daily-changing anonymous code. Website analytics loads only after consent. Reports read the `reporting` views, which contain no personal data, and Power BI will use the same views through a read-only login.

## 11. Security

Summarised here, detailed in [Security and Compliance](KWELI_Security_and_Compliance.md): one public entrance, private API and database, secrets in Key Vault, managed identity rather than storage keys, least-privilege database roles, rate limits, append-only audit log.

## 12. Data flow

```mermaid
flowchart LR
  Buyer -->|search, enquiry| Web
  Seller -->|listing, documents| Web
  Web --> API
  API -->|public fields only| Web
  API -->|structured data| DB[(Database)]
  API -->|files| Blob[(Private storage)]
  Partner -->|findings for assigned check| Web
  Staff -->|decisions, payments| Web
  API -->|messages| Mail[Email and SMS] --> Buyer & Seller
  DB -->|no personal data| Reports --> Staff
```

**Boundary that matters most:** public responses use their own Pydantic models that list allowed fields. A new private column cannot appear publicly unless someone adds it on purpose.

## 13. Main workflows

Rules and status tables are in [Workflow Design](KWELI_Workflow_Design.md).

### Seller submits a listing

```mermaid
sequenceDiagram
  actor S as Seller
  participant A as API
  participant B as Blob
  actor R as Reviewer
  S->>A: Create draft
  S->>A: Ask for upload link
  S->>B: Upload photographs and documents
  S->>A: Attach files to listing
  S->>A: Submit
  A->>A: Check completeness
  alt Something missing
    A-->>S: List of missing items
  else Complete
    A->>R: Listing in queue
    R->>A: Approve, reject or request changes
    A-->>S: Email and in-app result
  end
```

### Property verification

```mermaid
sequenceDiagram
  actor R as Reviewer
  actor P as Partner
  participant A as API
  actor M as Second approver
  R->>A: Start document review, checklist copied
  R->>A: Record search date, findings, limits, pass
  R->>A: Assign inspection to partner
  P->>A: Visit record, photographs, findings
  R->>A: Accept inspection result
  M->>A: Approve KWELI Verified
  A->>A: All checks current? No red flag? Approver independent?
  A-->>M: Badge live, or refusal with reason
```

### Buyer enquiry

```mermaid
sequenceDiagram
  actor B as Buyer
  participant A as API
  actor K as KWELI staff
  actor S as Seller
  B->>A: POST /enquiries
  A-->>B: Reference KW-ENQ-000123
  A->>K: Notify
  A->>S: Notify, without buyer contact details
  K->>B: Qualify by phone or WhatsApp
  K->>A: Mark introduced, time recorded
  A->>S: Buyer contact released
  B->>A: Request viewing
  K->>A: Confirm time
```

The seller sees the message at once, and the buyer's contact details when KWELI marks the introduction. That moment is KWELI's evidence for commission [C18, R2, R9].

### Featured listing payment

```mermaid
sequenceDiagram
  actor S as Seller
  participant A as API
  actor F as Finance
  S->>A: Request promotion
  F->>A: Set price and dates
  A-->>S: Payment instructions
  S->>F: Pays outside the platform
  F->>A: Record and confirm payment
  F->>A: Activate
  A->>A: Payment confirmed or waiver recorded?
  A-->>S: Featured, ends automatically
```

### Commission

```mermaid
sequenceDiagram
  actor F as Finance
  participant A as API
  actor S as Seller
  F->>A: Record signed agreement
  F->>A: Create transaction from enquiry
  A->>A: Copy terms, calculate expected commission
  F->>A: Record sale price and due event
  A->>A: Calculate commission due
  F->>A: Issue invoice record
  S->>F: Pays KWELI directly
  F->>A: Confirm payment
  A->>A: Part paid or paid
```

## 14. Environments

| | Development | Staging | Production |
|---|---|---|---|
| Where | Your Windows PC, Docker Desktop | Azure, scaled to zero when idle | Azure |
| Database | PostgreSQL container | Small separate server, stopped when unused | Managed server with backups |
| Storage | Azurite container | Separate storage account | Separate storage account |
| Email and SMS | Mailpit screen, codes shown in the log | Real provider, allow-listed recipients | Real provider |
| Data | Sample data | Invented data only | Real |

## 15. Growing to East Africa

Countries, currencies, regions, tenure, checklists and legal text are data. A second country normally needs new rows, a country selector, a legal page set and possibly an extra SMS provider. If a law requires data to stay in a country, deploy a second copy of the same images with its own database and storage, which this design allows without a rewrite.

## 16. Technical risks

| Risk | Response |
|---|---|
| Founder is the only operator | Managed services, one repository, written runbooks |
| Azure has no region in Uganda. South Africa North is the assumed host | Confirm legal basis [L4], cache public pages, test speed from Kampala |
| Map or SMS charges grow | Map on request only, rate limits on codes, budget alerts |
| Small database runs out of capacity | Watch CPU credits, resize in minutes |
| Generated code is not understood by its owner | One phase at a time, with an explanation and a test for each |
