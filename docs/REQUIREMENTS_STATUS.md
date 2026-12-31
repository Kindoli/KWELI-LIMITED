# Requirements status

Updated at the end of every phase. **Pending**: not started. **Partly**: some of it works. **Built**: tested, waiting for Eddie. **Done**: built, tested and accepted by Eddie.

| ID | Requirement | Priority | Phase | Status |
|---|---|---|---|---|
| ACC-1 | Register with name, email, password. Record the version of terms and privacy notice accepted | M | 3 | Done |
| ACC-2 | Verify email by a single-use link | M | 3 | Done |
| ACC-3 | Verify telephone by a one-time code. Mandatory before a seller submits a listing | M | 3 | Done |
| ACC-4 | Log in and out. A password reset ends all sessions | M | 3 | Done |
| ACC-5 | Reset a forgotten password without revealing whether an account exists | M | 3 | Done |
| ACC-6 | Support several roles per user, enforced on the server | M | 3 | Done |
| ACC-7 | Require multi-factor login for staff and partners [R11] | M | 3 | Done |
| ACC-8 | Suspend and reinstate accounts with a reason | M | 10 | Pending |
| ACC-9 | Let users request a copy or deletion of their data | M | 10 | Pending |
| SEL-1 | Create a seller profile as individual owner, landowner, agent, agency or developer | M | 4 | Built, waiting for Eddie |
| SEL-2 | Upload identity or business documents to private storage | M | 6 | Pending |
| SEL-3 | Let an agency add team members with owner, manager or agent permission | S | 6 | Pending |
| SEL-4 | Show a public seller page without private contact or identity details | M | 6 | Pending |
| SEL-5 | Review sellers and record the result separately from property checks | M | 7 | Pending |
| PRP-1 | Create a land or home draft, with fields that suit the category | M | 4 | Built, waiting for Eddie |
| PRP-2 | Upload 5 to 30 photographs, choose a cover, order them, add alternative text | M | 4 | Built, waiting for Eddie |
| PRP-3 | Upload private supporting documents by type | M | 4 | Built, waiting for Eddie |
| PRP-4 | Check completeness at submission and list what is missing | M | 4 | Built, waiting for Eddie |
| PRP-5 | Return a published listing to review when a material fact changes | M | 4 | Built, waiting for Eddie |
| PRP-6 | Pause, mark under offer, mark sold, or withdraw, with a reason | M | 4 | Built, waiting for Eddie |
| PRP-7 | Keep the full status history | M | 4 | Built, waiting for Eddie |
| PRP-8 | Expire listings after 90 days unless the seller confirms availability | M | 6 | Pending |
| PRP-9 | Record tenure, private title reference, and declared encumbrances and occupants | M | 4 | Built, waiting for Eddie |
| PRP-10 | Let the seller choose approximate or exact public map position. Approximate is the default | M | 4 | Built, waiting for Eddie |
| SRC-1 | Keyword search over title, description, location | M | 5 | Pending |
| SRC-2 | Filter by category, location, price, size, bedrooms, bathrooms, tenure, verification status, amenities | M | 5 | Pending |
| SRC-3 | Sort by relevance, newest, price, size | M | 5 | Pending |
| SRC-4 | Page results with a shareable address | M | 5 | Pending |
| SRC-5 | Browse by location | M | 5 | Pending |
| SRC-6 | Show featured (labelled) and latest listings | M | 5 | Pending |
| SRC-7 | Suggest similar properties | S | 5 | Pending |
| ENQ-1 | Enquire with or without an account | M | 8 | Pending |
| ENQ-2 | Notify the seller and KWELI, and confirm to the buyer | M | 8 | Pending |
| ENQ-3 | Track enquiry status and its history | M | 8 | Pending |
| ENQ-4 | Request a viewing or remote inspection | M | 8 | Pending |
| ENQ-5 | Save properties | M | 8 | Pending |
| ENQ-6 | Save searches. Email alerts are **S** | M | 8 | Pending |
| ENQ-7 | Report a suspicious listing | M | 8 | Pending |
| ENQ-8 | Give each enquiry a reference that proves the introduction | M | 8 | Pending |
| VER-1 | Four separate statuses [C14] | M | 7 | Pending |
| VER-2 | Record who, what, when, result, evidence, limitations, expiry | M | 7 | Pending |
| VER-3 | Use a checklist for each type of check | M | 7 | Pending |
| VER-4 | Give partners access only to their assigned checks | M | 7 | Pending |
| VER-5 | Require a second person to approve KWELI Verified [R7] | M | 7 | Partly: enforced in the database |
| VER-6 | Remove a badge automatically when its check expires | M | 7 | Partly: enforced in the database |
| VER-7 | Revoke a status immediately with a reason | M | 7 | Pending |
| VER-8 | Explain each status publicly, including its limits | M | 7 | Partly: definitions page and pop-ups are built |
| MON-1 | Create, schedule, activate and end featured listings | M | 9 | Pending |
| MON-2 | Record and confirm payments manually | M | 9 | Pending |
| MON-3 | Show views and enquiries during a promotion | S | 9 | Pending |
| MON-4 | Record commission agreements: percentage, fixed, or percentage with minimum | M | 9 | Pending |
| MON-5 | Block publication without an active agreement [C18]. An administrator can waive with a reason | M | 9 | Pending |
| MON-6 | Record transactions and outcomes | M | 9 | Pending |
| MON-7 | Calculate commission from the agreement's own terms | M | 9 | Pending |
| MON-8 | Track part payments and balances | M | 9 | Pending |
| MON-9 | Record invoices with a separate tax amount | M | 9 | Pending |
| MON-10 | Report expected, due and collected commission | M | 9 | Pending |
| MON-11 | Collect payments through a gateway | L | Later | Pending |
| ADM-1 | Dashboard of queues and key figures | M | 10 | Pending |
| ADM-2 | Approve, reject or request changes, always with a reason for the last two | M | 7 | Pending |
| ADM-3 | Manage users and roles | M | 10 | Pending |
| ADM-4 | Keep an audit log that the application cannot edit | M | 7 | Partly: protected in the database |
| ADM-5 | Reports with date range and CSV export | M | 10 | Pending |
| ADM-6 | Handle listing reports and support requests | M | 10 | Pending |
| ADM-7 | Edit operating settings such as expiry periods | S | 10 | Pending |
| NOT-1 | Email for account, enquiry, review and expiry events | M | 3 | Partly: account emails. Others come with their features |
| NOT-2 | In-app notifications | M | 8 | Pending |
| NOT-3 | SMS for one-time codes only | M | 3 | Done |
| NOT-4 | "Continue on WhatsApp" with KWELI after an enquiry is recorded | S | 8 | Pending |
| SEO-1 | Readable addresses, titles, descriptions, sitemap, canonical links | M | 5 | Pending |
| SEO-2 | Structured data where appropriate | M | 5 | Pending |
| SEO-3 | Analytics only after consent | M | 12 | Pending |
| NFR-1 | Largest Contentful Paint at or below 2.5 s for 75% of mobile visits | M | 11 | Pending |
| NFR-2 | 99.5% monthly availability | M | 12 | Pending |
| NFR-3 | WCAG 2.2 level AA | M | 1 to 11 | Partly: Phase 1 pages pass automated checks |
| NFR-4 | Controls in KWELI_Security_and_Compliance are in place, with no open high-severity finding at launch | M | 0 to 11 | Partly: secrets kept out of Git, audits in CI |
| NFR-5 | Lose at most 1 hour of data, restore within 8 hours | M | 12 | Pending |
| NFR-6 | Usable from 360 px width | M | 1 to 11 | Partly: Phase 1 pages tested from 360 px |
| NFR-7 | Hosting and messaging target at or below USD 150 a month at launch volume [A] | M | 12 | Pending |
| NFR-8 | Currency, country, phone format and legal text are data, not code | M | 2 | Partly: currencies, countries and document versions are data |
