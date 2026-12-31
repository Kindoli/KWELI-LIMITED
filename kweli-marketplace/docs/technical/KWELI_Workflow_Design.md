# KWELI Workflow Design

Statuses here are exactly those in the [database](KWELI_Database_Design.md). Diagrams of who talks to whom are in [System Architecture](KWELI_System_Architecture.md), section 13.

## 1. Seller journey

| Step | Seller does | System does | Requirement |
|---|---|---|---|
| 1 | Registers | Creates the account, sends a link | ACC-1, ACC-2 |
| 2 | Confirms email and phone | Stores the times confirmed | ACC-3 |
| 3 | Chooses a category | Creates the seller profile, adds the seller role | SEL-1 |
| 4 | Sends identity or business documents | Stores them privately, scans, opens a seller check | SEL-2, SEL-5 |
| 5 | Agrees commission terms with KWELI | Finance records the signed agreement | MON-4 |
| 6 | Creates a draft, photographs, documents | Saves at each step | PRP-1 to 3 |
| 7 | Submits | Checks completeness, locks editing | PRP-4 |
| 8 | Answers any questions | Returns to `submitted` when resent | ADM-2 |
| 9 | | Reviewer approves: live for 90 days | ADM-2, PRP-8 |

Seller verification and listing review can run at the same time. A listing may be drafted before the seller is verified, but cannot be **published** until the seller check has passed.

### Documents requested by seller category

| Category | Requested |
|---|---|
| Individual owner, landowner | National ID or passport |
| Agent | National ID or passport, licence if one applies [L2] |
| Agency, developer | Company registration document, tax certificate, ID of the person acting, authority letter |
| Anyone selling for another person | Written authority from the owner |

### Required to submit a listing

Title, description of at least 80 characters, price, tenure (and lease years), land size for land, bedrooms and bathrooms for homes, position, answers on title, encumbrances and occupants, 5 to 30 photographs with a cover, and a title document or an explanation of why none exists.

## 2. Listing statuses

```mermaid
stateDiagram-v2
  [*] --> draft
  draft --> submitted
  submitted --> changes_requested
  changes_requested --> submitted
  submitted --> published
  submitted --> rejected
  rejected --> draft
  published --> submitted: material change
  paused --> submitted: material change
  under_offer --> submitted: material change
  expired --> submitted: material change or new review
  published --> paused
  paused --> published
  published --> under_offer
  under_offer --> published
  under_offer --> sold
  published --> sold
  published --> expired
  expired --> published: confirmed available
  draft --> withdrawn
  changes_requested --> withdrawn
  published --> withdrawn
  paused --> withdrawn
  expired --> withdrawn
  sold --> [*]
  withdrawn --> [*]
```

| Change | Who | Conditions |
|---|---|---|
| draft or changes_requested → submitted | Seller | Complete. Email and phone verified |
| submitted → published | Reviewer, admin | Seller check current. Active agreement or recorded waiver (MON-5) |
| submitted → changes_requested or rejected | Reviewer, admin | Reason required, sent to seller |
| rejected → draft | Seller | |
| published, paused, under_offer or expired → submitted | System | Material change (PRP-5), once the seller confirms. The type of property counts as material too. The price is compared with the last approved price, so small steps cannot add up unseen |
| expired → submitted | Seller | Needed when it expired more than 30 days ago |
| published ↔ paused | Seller, reviewer, admin | Staff pause needs a reason. **Only staff can lift a staff pause** |
| published ↔ under_offer, → sold | Seller, staff | Sold prompts Finance to open or close a transaction |
| published → expired | System | 90 days, reminders at 14 and 3 days before |
| expired → published | Seller | Confirms availability within 30 days, otherwise resubmits |
| → withdrawn | Seller, admin | Reason required |

`published` and `under_offer` are public. A sold listing shows for 30 days without enquiry, then its address leads to similar properties.

## 3. Verification

### What each status means

Definitions and the standard limitation text are in the PRD, section 4. In short: **Seller Verified** is about the person. **Documents Reviewed** is about papers on a date. **Independently Inspected** is about the site on a date. **KWELI Verified** means all three are current and an independent person approved. **None guarantees ownership** [C14].

### Check statuses

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> assigned
  assigned --> in_review
  pending --> in_review
  in_review --> info_requested
  info_requested --> in_review
  in_review --> passed
  in_review --> failed
  passed --> revoked
  failed --> [*]
  revoked --> [*]
```

Seller checks use the same statuses except `assigned`. A new check is a new record, so history is never overwritten.

### What is recorded

| Your requirement | Where |
|---|---|
| Who conducted it | `performed_by`, `partner_id` |
| What was checked | `scope_checked`, `verification_checklists` |
| When | `performed_at`, `registry_search_date`, `inspection_records.inspected_on` |
| Result | `status`, `result_notes` (private), `public_summary` |
| Evidence | `verification_documents` |
| Limitations | `limitations`, required to pass |
| Expiry | `valid_until`, required to pass |

### Document review, step by step

1. Reviewer opens the check. The checklist is copied from settings.
2. KWELI or its legal partner obtains a **fresh registry search**. The Ministry's portal is at [ugnlis.mlhud.go.ug](https://ugnlis.mlhud.go.ug/public). Searches are reported to need [volume and folio, or county, block and plot](https://globallawexperts.com/how-to-check-land-title-in-uganda-online/). Do not rely on a search supplied by the seller.
3. Compare owner, parcel, tenure and encumbrances with the listing.
4. Ask about family consent and occupants. The [Land Act](https://faolex.fao.org/docs/pdf/uga19682.pdf) (1998 text, sections 30 and 40) protects certain occupants and requires consent for some family land. A lawyer must confirm current law and section numbers [L10].
5. Record findings. Any concern sets the **red flag**, which blocks a pass.
6. Validity runs 90 days from the **search date**, not from the review date.

### Inspection

The partner sees one assignment with the position, contact arrangements and checklist. They record the measured position, access, occupants, boundary marks, condition and dated photographs. If the measured position is more than 100 m from the listing, the system raises a concern. Only a registered surveyor's boundary opening can support a statement about boundaries.

### Working with professional partners

- Staff register the firm, profession and registration number, and check the number before activating it.
- Partners use named accounts with multi-factor login, see only assigned checks, and lose access when a check closes.
- A partner's findings are accepted by a reviewer before they become public.
- A partner with an interest in the property must decline.

### A solo founder and the second-person rule

If you perform a check yourself, someone else must approve KWELI Verified. Until a reviewer or partner is active, publish with the individual badges and do not award KWELI Verified. The database enforces this.

### Expiry and revocation

Badges vanish when `valid_until` passes, because they are calculated on read. The job warns staff and the seller 14 days before. Revocation needs a reason, acts immediately, and is audited. When a document review or inspection is revoked for suspected fraud, the listing is paused.

## 4. Buyer journey and enquiry statuses

```mermaid
stateDiagram-v2
  [*] --> new
  new --> contacted
  new --> spam
  contacted --> introduced
  contacted --> lost
  introduced --> viewing
  introduced --> negotiating
  viewing --> negotiating
  introduced --> lost
  viewing --> lost
  negotiating --> won
  negotiating --> lost
  won --> [*]
  lost --> [*]
  spam --> [*]
```

| Status | Meaning | Set by |
|---|---|---|
| new | Received | System |
| contacted | KWELI has spoken to the buyer | Staff |
| introduced | Buyer's contact released to the seller, time recorded | **Staff only** |
| viewing | A viewing is confirmed | System |
| negotiating | Terms under discussion | Seller or staff |
| won | Transaction completed | System, from the transaction |
| lost | Ended, reason required | Seller or staff |
| spam | Not genuine | Staff |

Follow-up dates are created 7, 30 and 90 days after the introduction and appear in the staff queue.

**Remote buyers** choose *video* or *representative* viewing. A representative must be named by the buyer. KWELI does not act for the buyer in the MVP.

## 5. Transactions and commission

| Transaction status | Meaning |
|---|---|
| in_progress | Buyer and seller are negotiating |
| agreement_signed | Sale agreement signed, date recorded |
| completed | Sale finished, price and date recorded |
| fell_through | Ended without a sale |

**Calculation**

| Type | Commission |
|---|---|
| `percentage` | price × percentage ÷ 100 |
| `fixed` | the fixed amount |
| `percentage_with_minimum` | the larger of price × percentage ÷ 100 and the minimum |

Round half up to the currency's minor units. The agreement chosen is the active one for that property, or else the seller-wide one, **on the date of introduction**.

| Commission status | When |
|---|---|
| expected | Transaction created. Uses expected price |
| due | The agreement's due event happens. Uses sale price |
| part_paid, paid | Confirmed payments reach part or all of the amount |
| disputed | Seller contests. Reason recorded |
| waived, cancelled | Admin decision with reason, or sale fell through |

If the due event is `sale_agreement_signed` and the sale later collapses, the agreement's own wording decides what happens. Ask the lawyer to cover it.

## 6. Featured listings

`requested` → `awaiting_payment` → `active` → `ended`, or `cancelled` from any earlier point.

Activation needs a published listing, a free slot, and a confirmed payment for the agreed price or a recorded waiver. The job ends promotions at `ends_at`. If a listing leaves public view, promotion stops showing. Finance decides on any extension.

## 7. Reports of suspicious listings

1. A fraud report enters the top of the queue and alerts staff.
2. If credible, staff pause the listing. The target is within 4 working hours.
3. Investigate, record the outcome, tell the reporter it was handled.
4. If upheld: revoke badges, reject the listing, suspend the seller, contact buyers who enquired, and take legal advice on reporting.
