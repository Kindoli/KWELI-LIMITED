# 04. KWELI Product Requirements Document (PRD)

This is the source of truth for what the product does. Labels and IDs refer to the [decision register](../README.md). Priorities: **M** must (MVP), **S** should (MVP if time allows), **L** later.

## 1. Purpose and scope

Build a website where buyers discover checked land and homes in Uganda, understand what was checked, and enquire. Sellers submit and manage listings. KWELI staff verify, publish, follow transactions and manage revenue.

**In scope for the MVP:** public website, buyer, seller and administrator areas, partner access for assigned checks, manual payments.

**Out of scope:** rentals [A1], vehicles [C5], mobile apps [C8], holding purchase money [C9], automated land-registry lookups, valuations, mortgages, online signing of sale agreements.

## 2. Users and roles

| Role | Can do |
|---|---|
| Visitor | Search, view listings, enquire, report a listing |
| Buyer | Visitor, plus saved properties, saved searches, enquiry history |
| Seller | Manage own seller profiles and listings, by team permission: owner, manager or agent |
| Partner | See only assigned checks, submit findings (advocates, surveyors) |
| Reviewer | Verify sellers and properties, moderate listings, manage enquiries |
| Finance | Featured listings, payments, agreements, transactions, commissions |
| Administrator | Everything above, plus users, roles, settings and audit log |

One person may hold several roles. The founder will hold administrator at first.

## 3. Functional requirements

### Accounts (ACC)

| ID | Requirement | P |
|---|---|---|
| ACC-1 | Register with name, email, password. Record the version of terms and privacy notice accepted | M |
| ACC-2 | Verify email by a single-use link | M |
| ACC-3 | Verify telephone by a one-time code. Mandatory before a seller submits a listing | M |
| ACC-4 | Log in and out. A password reset ends all sessions | M |
| ACC-5 | Reset a forgotten password without revealing whether an account exists | M |
| ACC-6 | Support several roles per user, enforced on the server | M |
| ACC-7 | Require multi-factor login for staff and partners [R11] | M |
| ACC-8 | Suspend and reinstate accounts with a reason | M |
| ACC-9 | Let users request a copy or deletion of their data | M |

### Sellers (SEL)

| ID | Requirement | P |
|---|---|---|
| SEL-1 | Create a seller profile as individual owner, landowner, agent, agency or developer | M |
| SEL-2 | Upload identity or business documents to private storage | M |
| SEL-3 | Let an agency add team members with owner, manager or agent permission | S |
| SEL-4 | Show a public seller page without private contact or identity details | M |
| SEL-5 | Review sellers and record the result separately from property checks | M |

### Properties (PRP)

| ID | Requirement | P |
|---|---|---|
| PRP-1 | Create a land or home draft, with fields that suit the category | M |
| PRP-2 | Upload 5 to 30 photographs, choose a cover, order them, add alternative text | M |
| PRP-3 | Upload private supporting documents by type | M |
| PRP-4 | Check completeness at submission and list what is missing | M |
| PRP-5 | Return a published listing to review when a material fact changes | M |
| PRP-6 | Pause, mark under offer, mark sold, or withdraw, with a reason | M |
| PRP-7 | Keep the full status history | M |
| PRP-8 | Expire listings after 90 days unless the seller confirms availability | M |
| PRP-9 | Record tenure, private title reference, and declared encumbrances and occupants | M |
| PRP-10 | Let the seller choose approximate or exact public map position. Approximate is the default | M |

Material facts: price increase or reduction above 10%, size, tenure, location, title reference, declared encumbrances or occupants, seller. Changing location, size, tenure or title reference also suspends property badges.

### Search (SRC)

| ID | Requirement | P |
|---|---|---|
| SRC-1 | Keyword search over title, description, location | M |
| SRC-2 | Filter by category, location, price, size, bedrooms, bathrooms, tenure, verification status, amenities | M |
| SRC-3 | Sort by relevance, newest, price, size | M |
| SRC-4 | Page results with a shareable address | M |
| SRC-5 | Browse by location | M |
| SRC-6 | Show featured (labelled) and latest listings | M |
| SRC-7 | Suggest similar properties | S |

### Enquiries and buyers (ENQ)

| ID | Requirement | P |
|---|---|---|
| ENQ-1 | Enquire with or without an account | M |
| ENQ-2 | Notify the seller and KWELI, and confirm to the buyer | M |
| ENQ-3 | Track enquiry status and its history | M |
| ENQ-4 | Request a viewing or remote inspection | M |
| ENQ-5 | Save properties | M |
| ENQ-6 | Save searches. Email alerts are **S** | M |
| ENQ-7 | Report a suspicious listing | M |
| ENQ-8 | Give each enquiry a reference that proves the introduction | M |

### Verification (VER)

| ID | Requirement | P |
|---|---|---|
| VER-1 | Four separate statuses [C14] | M |
| VER-2 | Record who, what, when, result, evidence, limitations, expiry | M |
| VER-3 | Use a checklist for each type of check | M |
| VER-4 | Give partners access only to their assigned checks | M |
| VER-5 | Require a second person to approve KWELI Verified [R7] | M |
| VER-6 | Remove a badge automatically when its check expires | M |
| VER-7 | Revoke a status immediately with a reason | M |
| VER-8 | Explain each status publicly, including its limits | M |

### Monetisation (MON)

| ID | Requirement | P |
|---|---|---|
| MON-1 | Create, schedule, activate and end featured listings | M |
| MON-2 | Record and confirm payments manually | M |
| MON-3 | Show views and enquiries during a promotion | S |
| MON-4 | Record commission agreements: percentage, fixed, or percentage with minimum | M |
| MON-5 | Block publication without an active agreement [C18]. An administrator can waive with a reason | M |
| MON-6 | Record transactions and outcomes | M |
| MON-7 | Calculate commission from the agreement's own terms | M |
| MON-8 | Track part payments and balances | M |
| MON-9 | Record invoices with a separate tax amount | M |
| MON-10 | Report expected, due and collected commission | M |
| MON-11 | Collect payments through a gateway | L |

### Administration (ADM)

| ID | Requirement | P |
|---|---|---|
| ADM-1 | Dashboard of queues and key figures | M |
| ADM-2 | Approve, reject or request changes, always with a reason for the last two | M |
| ADM-3 | Manage users and roles | M |
| ADM-4 | Keep an audit log that the application cannot edit | M |
| ADM-5 | Reports with date range and CSV export | M |
| ADM-6 | Handle listing reports and support requests | M |
| ADM-7 | Edit operating settings such as expiry periods | S |

### Notifications (NOT) and discovery (SEO)

| ID | Requirement | P |
|---|---|---|
| NOT-1 | Email for account, enquiry, review and expiry events | M |
| NOT-2 | In-app notifications | M |
| NOT-3 | SMS for one-time codes only | M |
| NOT-4 | "Continue on WhatsApp" with KWELI after an enquiry is recorded | S |
| SEO-1 | Readable addresses, titles, descriptions, sitemap, canonical links | M |
| SEO-2 | Structured data where appropriate | M |
| SEO-3 | Analytics only after consent | M |

## 4. Verification definitions

| Status | Applies to | It means | It does not mean | Valid [R8] |
|---|---|---|---|---|
| **Seller Verified** | Seller | KWELI compared identity or business documents with the person or company, and confirmed email and telephone | The seller owns the property, or is honest | 12 months |
| **Documents Reviewed** | Property | A reviewer or legal partner compared the seller's documents with a dated registry search and recorded findings | Ownership is guaranteed, or nothing changed since the search | 90 days |
| **Independently Inspected** | Property | A named person visited, confirmed location and visible condition, and recorded evidence | Boundaries are certified (unless a registered surveyor did so), or structural soundness | 180 days |
| **KWELI Verified** | Property | All three above are current, no unresolved red flag exists, and a second person approved | A guarantee, insurance or legal advice | Until the first of the three expires |

Standard text beside every badge [L7]: *"This records checks made on the dates shown. It is not a guarantee of ownership or legal advice. Use your own advocate and surveyor before paying."*

## 5. Listing data

| Field | Land | Home | Public |
|---|---|---|---|
| Title, description, price, negotiable | Required | Required | Yes |
| Tenure: mailo, freehold, leasehold, customary | Required | Required | Yes |
| Remaining lease years | If leasehold | If leasehold | Yes |
| Land size and unit (acres, decimals, square metres, hectares) | Required | Optional | Yes |
| Bedrooms, bathrooms, floor area, year built, condition | No | Bedrooms and bathrooms required | Yes |
| Title available, title reference | Required answer | Required answer | Answer yes, reference **no** |
| Declared encumbrances, occupants | Required answer | Required answer | Summary only |
| Road access, water, electricity | Optional | Optional | Yes |
| Exact coordinates and address | Required | Required | Only if the seller chooses |

Sizes are stored in square metres and shown in the seller's unit. 1 acre = 4,046.856 m². 1 decimal = 40.46856 m².

## 6. Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-1 | Largest Contentful Paint at or below 2.5 s for 75% of mobile visits |
| NFR-2 | 99.5% monthly availability |
| NFR-3 | WCAG 2.2 level AA |
| NFR-4 | Controls in KWELI_Security_and_Compliance are in place, with no open high-severity finding at launch |
| NFR-5 | Lose at most 1 hour of data, restore within 8 hours |
| NFR-6 | Usable from 360 px width |
| NFR-7 | Hosting and messaging target at or below USD 150 a month at launch volume [A] |
| NFR-8 | Currency, country, phone format and legal text are data, not code |

## 7. Dependencies

Legal answers L1 to L10, a sending domain for email, an SMS provider covering Uganda, a maps account, an Azure subscription, a logo set [R10], and photographs with permission to use them.

## 8. Success measures

As in the [Business Plan](01_KWELI_Business_Plan.md), section 8.
