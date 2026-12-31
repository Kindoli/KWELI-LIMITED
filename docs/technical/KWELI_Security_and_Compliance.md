# KWELI Security and Compliance

This is engineering design, not legal advice. Items marked [L] need a qualified Ugandan lawyer, tax adviser or the regulator.

## 1. What we protect

| Asset | Worst outcome | Main controls |
|---|---|---|
| Identity and title documents | Identity theft, property fraud | Private storage, 5-minute links, logged access, staff MFA |
| Verification badges | A fraudster looks trustworthy | Mandatory evidence, second approver, expiry, database guard |
| Buyer and seller contacts | Scams, lost commission | Private fields, release at introduction |
| Payment and commission records | Loss, disputes | Finance role, audit log, no editing after activation |
| Administrator accounts | All of the above | MFA, short sessions, few holders |

## 2. Control checklist

Tick each before launch. "Proof" says how.

| Area | Control | Proof |
|---|---|---|
| Authentication | Argon2id hashing. 12-character minimum, common passwords refused. Same answer for unknown accounts | Unit and API tests |
| | MFA for reviewer, finance, admin, partner (ACC-7). Each code works once | API test |
| | Links and codes are stored only as hashes, encrypted while they wait to be sent, and erased afterwards | API and queue tests |
| | The visitor's address comes from our own hosting, never from the visitor | Test, and a check on staging |
| Authorisation | Every endpoint declares its permission. A test fails if one does not | Automated route test |
| | Ownership checked on every record. Others' records return 404 | Tests in API Specification, section 8 |
| Role-based access | Roles read from the database on each request, so changes act at once | API test |
| Sessions | Random 256-bit value, only its hash stored. `Secure`, `HttpOnly`, `SameSite=Lax`, `__Host-` prefix. New value after login and role change | Header test |
| CSRF | `Origin` allow-list and `X-KWELI-Request` header on every change | API test |
| SQL injection | SQLAlchemy parameters only. No SQL built from text | Lint rule, review |
| XSS | React escaping, no `dangerouslySetInnerHTML`, strict Content Security Policy | Lint rule, header test |
| Uploads | Real type checked from content, size limits, random names, photographs re-encoded, documents scanned, wrong types refused | File tests |
| Private storage | No public access. Links last 5 minutes after a permission check. Every opening logged | Test plus Azure policy |
| Encryption in transit | HTTPS only, HSTS, TLS to the database | Scan |
| Encryption at rest | Azure default, plus application encryption of title references and MFA secrets, key in Key Vault | Inspection |
| Sensitive data | Public responses list allowed fields. Logs never contain passwords, codes, documents or contacts | Test, log review |
| Audit | Append-only. Database refuses change. Covers roles, badges, decisions, payments, private document access | Tested in the schema |
| Backups | Point-in-time restore, separate weekly copy, restore rehearsed | Rehearsal record |
| Rate limits | API Specification, section 5 | API test |
| Suspension | Ends sessions, hides sole-owner listings, needs a reason | API test |
| Retention | Nightly deletion using `delete_after` | Test. Periods [L9] |
| Secrets | Environment variables locally, Key Vault in Azure. GitHub scanning and push protection on | Settings check |
| Dependencies | Dependabot, `pip-audit`, `npm audit` in CI. High severity blocks release | CI |
| Database access | Application role cannot change structure or edit the audit log. Migration role is separate. No public database access in production | Inspection |

The [Next.js project announced a security release for December 2026](https://nextjs.org/blog/upcoming-nextjs-security-release-december-2026.md). Start Phase 0 on the newest patched 16.x release and apply security patches promptly.

## 3. Responding to an incident

1. **Contain**: suspend accounts, pause listings, change secrets.
2. **Preserve**: export audit and access logs.
3. **Assess**: whose data, what kind, how many.
4. **Notify**: the Data Protection and Privacy Act requires controllers to notify the Personal Data Protection Office of a breach. Confirm timing and wording now, not during an incident [L3].
5. **Recover and learn**: restore, fix, record.

For a **fraudulent listing**: pause it, revoke badges, suspend the seller, contact every enquirer, take legal advice.

## 4. Compliance register for Uganda

*What sources say* is a starting point for professional advice, not a conclusion.

| Subject | What sources say | Question to answer | Ref |
|---|---|---|---|
| **Companies Act** | Governs incorporation, records and filings | Is KWELI LIMITED registered? What annual filings apply? Is the trademark clear? | L1 |
| **Property and real estate rules** | URA's guide [describes agents as licensed by the Ministry of Lands](https://ura.go.ug/en/real-estate-agents-ac/). A Real Estate Bill is [being fast-tracked](https://www.monitor.co.ug/uganda/news/national/govt-targets-fraud-unqualified-agents-in-real-estate-bill-5591178) | Does an introducing website need a licence now? What does the Bill change? | L2 |
| **Data Protection and Privacy Act, Cap 97** | Controllers, collectors and processors must [register, renew yearly and report yearly](https://afmpanga.com/compliance-with-registration-and-annual-compliance-report-under-the-data-protection-and-privacy-act-cap-97/) | Register before collecting data. Is a data protection officer needed? | L3 |
| **Personal data abroad** | Section 19 and Regulation 30 allow transfer with adequate protection or consent. The Office had [not published a list of adequate countries](https://www.globallegalpost.com/lawoverborders/data-protection-law-guide-1072382791/uganda-1366534992) according to that guide | Is hosting in South Africa acceptable? Is explicit consent needed? | L4 |
| **Financial information** | The same guide lists it as special personal data | Do payment and income details fall under this? | L3 |
| **Anti-money laundering** | [Guidance for the sector](https://fia.go.ug/wp-content/uploads/2025/10/Guidance-notes-for-real-estate-sector-June-2020.pdf) (2020) covers agents in sales, with registration, client checks, reporting of cash at or above UGX 20 million and suspicious transactions, a control officer, and 10-year records | Is KWELI an accountable person although it holds no purchase money? | L5 |
| **Electronic Transactions Act** | Not researched in detail | What must an online service display? Are electronic signatures valid for commission agreements? | L8 |
| **Tax** | VAT threshold [UGX 300m from July 2026](https://www.ey.com/en_gl/technical/tax-alerts/uganda-issues-tax-amendment-acts-for-2026) per EY, [250m](https://www.vatupdate.com/2026/06/23/uganda-raises-vat-registration-threshold-to-ugx-250-million/) per another source | VAT, withholding, EFRIS, treatment of buyers and sellers abroad | L6 |
| **Land Act** | [1998 text](https://faolex.fao.org/docs/pdf/uga19682.pdf): non-citizens cannot hold mailo or freehold, and leases to them are limited to 99 years (s.41). Family consent (s.40). Protected occupants (s.30) | Current law and numbering, and safe public wording | L10 |
| **Consumer and advertising law** | Not researched | Is "Without Fear" acceptable beside the stated limits? | L7 |
| **Payments** | Not researched | Does collecting only KWELI's own fees by mobile money need approval? What would escrow need? | L11 |

If L5 is answered yes, add before launch: a risk assessment, client due-diligence fields, a reporting procedure and training. The seller check and audit log already cover part of it.

## 5. Privacy by design

- Collect only what a step needs. Buyers can enquire without an account.
- Explain at the point of collection why an identity document is needed, who sees it and for how long.
- Keep marketing consent separate and unticked.
- Do not accept accounts from people under 18.
- Answer access and deletion requests through ACC-9 within the legal time limit [L3].
- Sign data-processing terms with Azure, email, SMS, maps and analytics providers.

## 6. East African expansion

Requirements vary by data, not by code: legal texts, consent versions, retention periods, checklists, document types, licence fields and tax rates all belong to a country. If a country requires local storage, a separate deployment of the same software serves it. Get local advice before collecting any data there.
