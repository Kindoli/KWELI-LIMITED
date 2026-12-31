# 06. KWELI MVP Scope and Feature Prioritisation

## The MVP in one sentence

Buyers in and outside Uganda can find checked land and homes in Greater Kampala and enquire, while KWELI can verify, publish, introduce and collect.

## What the MVP must prove

1. Sellers will submit good listings and sign commission terms.
2. Buyers trust the checks enough to enquire.
3. KWELI can follow a sale to a collected commission.

A feature that does not help prove one of these waits.

## Must have

| Area | Included | PRD |
|---|---|---|
| Public site | Home, search, land, homes, listing, seller page, trust and legal pages | SRC-1 to 6, SEL-4, VER-8, SEO-1 to 3 |
| Accounts | Registration, email and phone verification, login, reset, roles, staff multi-factor login | ACC-1 to 9 |
| Sellers | Profile, documents, listing wizard, listing management | SEL-1, 2, 4, 5; PRP-1 to 10 |
| Enquiries | Form, reference, tracking, viewing request, saved items, reports | ENQ-1 to 8 |
| Verification | Four statuses, checklists, evidence, expiry, partner access | VER-1 to 8 |
| Money | Agreements, transactions, commissions, invoices, featured, manual payments | MON-1, 2, 4 to 10 |
| Admin | Dashboard, queues, users, audit log, reports | ADM-1 to 6 |
| Messages | Email, in-app, SMS codes | NOT-1 to 3 |

## Should have: first to be cut

Team members (SEL-3), similar properties (SRC-7), saved-search email alerts (part of ENQ-6), promotion performance (MON-3), settings screen (ADM-7), WhatsApp handover (NOT-4).

They are ordered so that cutting them needs no redesign. The database supports all six from the start.

## Will not have in the MVP

| Feature | Reconsider when |
|---|---|
| Payment gateway | More than 20 featured payments a month |
| Vehicles | Property targets are met for two consecutive quarters |
| Rentals | Rental requests exceed 25% of enquiries |
| Mobile apps | Returning visitors exceed 40% of mobile use |
| In-site chat | Enquiry response time is good and buyers still ask for it |
| Seller subscriptions | 20 sellers hold 5 or more listings |
| Second language | A launch in a country or segment requires it |
| Automated registry search | An official, permitted interface exists |

## Build order

Value and risk set the order. Listings come before accounts for buyers, and verification comes before money.

```mermaid
flowchart LR
  P0[0 Foundation] --> P1[1 Brand and shell] --> P2[2 Database and API] --> P3[3 Accounts]
  P3 --> P4[4 Properties] --> P5[5 Search] --> P6[6 Seller area] --> P7[7 Verification]
  P7 --> P8[8 Enquiries and buyers] --> P9[9 Money] --> P10[10 Admin and reports]
  P10 --> P11[11 Hardening] --> P12[12 Launch] --> P13[13 Improve]
```

**First useful release** is the end of Phase 8. At that point a private beta can run, with agreements and commissions tracked in a spreadsheet if needed.

## Launch gate

All of: MVP acceptance criteria pass, 50 published listings, L1 to L7, L9 and L10 answered, a tested backup restore, and a takedown rehearsal completed in under 10 minutes.
