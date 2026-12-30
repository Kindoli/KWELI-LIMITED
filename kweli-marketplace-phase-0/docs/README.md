# KWELI documentation set

Version 1.0, 30 December 2026. Status: **approved by Eddie on 30 December 2026**. Development runs one phase at a time.

## How to read these documents

Every material statement carries one of four labels:

| Label | Meaning |
|---|---|
| **[C]** | Confirmed founder decision, taken from Eddie's brief or a later message |
| **[A]** | Assumption made so planning can proceed. Replace it when you have evidence |
| **[R]** | Recommendation. Accepted as the working plan when the blueprint was approved, and easy to revisit |
| **[L]** | Must be confirmed by a qualified Ugandan lawyer, tax adviser or regulator |

Order of authority: this register, then the PRD, then the other business documents, then the technical documents. If two documents disagree, the higher one wins and the lower one is corrected.

## Document map

| Business (source of truth) | Technical (derived from it) |
|---|---|
| [01 Business Concept and Plan](business/01_KWELI_Business_Plan.md) | [KWELI_System_Architecture](technical/KWELI_System_Architecture.md) |
| [02 Business Model Canvas](business/02_KWELI_Business_Model_Canvas.md) | [KWELI_Project_Structure](technical/KWELI_Project_Structure.md) |
| [03 Product Strategy](business/03_KWELI_Product_Strategy.md) | [KWELI_Database_Design](technical/KWELI_Database_Design.md) (with runnable `.sql` files) |
| [04 Product Requirements (PRD)](business/04_KWELI_PRD.md) | [KWELI_API_Specification](technical/KWELI_API_Specification.md) |
| [05 User Stories](business/05_KWELI_User_Stories.md) | [KWELI_UI_UX_Specification](technical/KWELI_UI_UX_Specification.md) |
| [06 MVP Scope](business/06_KWELI_MVP_Scope.md) | [KWELI_Workflow_Design](technical/KWELI_Workflow_Design.md) |
| [07 Revenue Model](business/07_KWELI_Revenue_Model.md) | [KWELI_Security_and_Compliance](technical/KWELI_Security_and_Compliance.md) |
| [08 Uganda Launch](business/08_KWELI_Uganda_Launch_Strategy.md) | [KWELI_SEO_and_Analytics](technical/KWELI_SEO_and_Analytics.md) |
| [09 East Africa Expansion](business/09_KWELI_East_Africa_Expansion.md) | [KWELI_Testing_Strategy](technical/KWELI_Testing_Strategy.md) |
| | [KWELI_Deployment_and_DevOps](technical/KWELI_Deployment_and_DevOps.md) |
| | [KWELI_Development_Roadmap](technical/KWELI_Development_Roadmap.md) |
| | [KWELI_MVP_Acceptance_Criteria](technical/KWELI_MVP_Acceptance_Criteria.md) |

Short on time? Read this page, 06 MVP Scope, 07 Revenue Model, then System Architecture.

## Decision register

### Confirmed [C]

| ID | Decision |
|---|---|
| C1 | Company name KWELI LIMITED, brand KWELI |
| C2 | Tagline "Without Fear." Brand promise "Discover. Verify. Own." |
| C3 | Uganda first, East Africa later |
| C4 | A marketplace connecting third-party sellers and buyers. KWELI does not initially buy and resell |
| C5 | Land, residential property and luxury homes first. Luxury cars after the property marketplace is established |
| C6 | Initial revenue: commission on completed transactions, and featured listings |
| C7 | 100% founder-owned initially, bootstrapped, costs managed carefully |
| C8 | Website first. Mobile apps may follow |
| C9 | KWELI does not hold property purchase funds in the MVP |
| C10 | Featured-listing payments may be confirmed manually in the MVP |
| C11 | Website palette is **gold on deep green, as in the logo**. This replaces the gold-on-black direction in the brief (Eddie, 30 December 2026) |
| C12 | Preferred stack: Next.js, React, TypeScript, Tailwind, shadcn/ui, FastAPI, SQLAlchemy, Alembic, PostgreSQL, Azure, Docker, GitHub Actions |
| C13 | Modular monolith |
| C14 | Four separate statuses: Seller Verified, Documents Reviewed, Independently Inspected, KWELI Verified. None is a guarantee of ownership |
| C15 | Commission terms differ by seller and are calculated from the agreed terms |
| C16 | No coding before approval, then one phase at a time |
| C17 | UGX first, other currencies later |
| C18 | A signed commission agreement is required before a listing is published. An administrator can waive it with a recorded reason (Eddie, 30 December 2026) |

### Assumptions [A]

| ID | Assumption | How to test it |
|---|---|---|
| A1 | Sales only at launch, no rentals | Count rental requests in enquiries |
| A2 | Launch area is Greater Kampala: Kampala, Wakiso (including Entebbe) and Mukono | Compare supply offers by district |
| A3 | English-only interface at launch | Ask in buyer interviews |
| A4 | The seller pays KWELI's commission | First 10 seller conversations |
| A5 | 3% average commission, for planning only. It is not a published price | First 10 signed agreements |
| A6 | UGX 150,000 for a 30-day featured listing, for planning only | Offer it to the first 20 sellers |
| A7 | UGX 350 million average completed sale, for planning only | Actual listing prices |
| A8 | Founder plus one part-time reviewer operate the platform at launch | Track review hours per listing |
| A9 | UGX 3,600 = USD 1 for planning | Update to the bank rate when budgeting |
| A10 | KWELI LIMITED's registration status is not known to this document set | Founder to confirm |

### Recommendations accepted with the blueprint [R]

| ID | Recommendation | Why |
|---|---|---|
| R2 | Agreements include an introduction period (suggested 12 months) covering buyers KWELI introduced | Property sales close slowly |
| R3 | Basic listing is free | Supply is the first constraint |
| R4 | Azure Container Apps, one small PostgreSQL server, Blob Storage | Lowest operational load that fits C12 |
| R5 | Server-side sessions in a secure cookie, not JWTs in the browser | Instantly revocable, simpler and safer for a website |
| R6 | Google Maps, loaded only when a visitor asks for the map | Controls cost and speeds up pages |
| R7 | KWELI Verified requires a current Seller Verified, Documents Reviewed and Independently Inspected, plus approval by a second person | Gives the badge a precise, defensible meaning |
| R8 | Validity: seller check 12 months, document review 90 days, inspection 180 days | A registry search is a snapshot, so badges must expire |
| R9 | KWELI's own number and an enquiry form are public. Seller phone numbers are not | Protects sellers from scraping and KWELI's introductions from leakage |
| R10 | Commission a vector logo set, including a version without the cars strapline | The supplied file is a square image with a background, and its strapline advertises cars, which are not sold at launch |
| R11 | Multi-factor login for all staff and partners | They can see identity documents and land titles |

### Legal and tax confirmations [L]

| ID | Question | Needed before |
|---|---|---|
| L1 | Is KWELI LIMITED registered, and are the name, trademark and domain available? | Any contract |
| L2 | Does KWELI need any licence to act as a property intermediary, and what will the forthcoming Real Estate Bill require? | Launch |
| L3 | Registration with the Personal Data Protection Office, renewal and annual report | Collecting personal data |
| L4 | Basis for storing Ugandans' personal data on Azure servers outside Uganda | Production |
| L5 | Is KWELI an accountable person under the Anti-Money Laundering Act? | Launch |
| L6 | VAT, withholding tax and EFRIS e-invoicing on commission and advertising | First invoice |
| L7 | Wording and liability for the four badges and the "Without Fear" claim | Launch |
| L8 | Whether commission agreements can be signed electronically | First agreement |
| L9 | Retention periods for identity, transaction and tax records | Production |
| L10 | Guidance shown to non-citizen buyers and on family consent | Launch |
| L11 | Licensing consequences of mobile-money collection or any later escrow | Adding a gateway |
