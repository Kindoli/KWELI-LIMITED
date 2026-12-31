# KWELI MVP Acceptance Criteria

The MVP is accepted when every **must** below is ticked by the founder with evidence. "Stories" refers to [User Stories](../business/05_KWELI_User_Stories.md).

## 1. Functional

| # | Criterion | Requirements | Stories | Phase |
|---|---|---|---|---|
| 1 | A visitor can search, filter, sort and share results | SRC-1 to SRC-6 | US-01, US-02 | 5 |
| 2 | Every badge shows what, who, when, until when, and limits | VER-1, VER-2, VER-8 | US-03 | 7 |
| 3 | An enquiry returns a reference and alerts seller and KWELI within a minute | ENQ-1, ENQ-2, ENQ-8, NOT-1, NOT-2 | US-04 | 8 |
| 4 | Viewings can be asked for and confirmed | ENQ-4 | US-05 | 8 |
| 5 | Buyers can save properties and searches, follow enquiries and report listings | ENQ-3, ENQ-5, ENQ-6, ENQ-7 | US-06, US-07 | 8 |
| 6 | Registration, verification, login, reset and MFA work as specified | ACC-1 to ACC-7, NOT-3 | US-08, US-09 | 3 |
| 7 | People can request their data or its deletion | ACC-9 | US-10 | 10 |
| 8 | A seller can register, send documents and maintain listings | SEL-1, SEL-2, SEL-4, PRP-1 to PRP-10 | US-11, US-13 to US-16 | 4, 6 |
| 9 | Staff can check sellers and properties using checklists and evidence | SEL-5, VER-3, VER-7 | US-18, US-19 | 7 |
| 10 | Partners see only their assigned work | VER-4 | US-20 | 7 |
| 11 | KWELI Verified needs all three checks and an independent approver, and ends by itself | VER-5, VER-6 | US-21 | 7 |
| 12 | Publication needs a current seller check and an agreement or a recorded waiver | ADM-2, MON-5 | US-22 | 7, 9 |
| 13 | Promotions need payment or a waiver, and are always labelled | MON-1, MON-2, MON-9 | US-17, US-23 | 9 |
| 14 | Commission follows each agreement's own terms, including part payment | MON-4, MON-6 to MON-8, MON-10 | US-24 | 9 |
| 15 | Staff can manage users, reports, support and settings, with a full audit trail | ADM-1, ADM-3 to ADM-6, ACC-8 | US-25 | 7, 10 |
| 16 | Published listings can be found by search engines, and private pages cannot | SEO-1 to SEO-3 | US-26 | 5, 12 |

**Should** items (SEL-3, SRC-7, MON-3, ADM-7, NOT-4, saved-search alerts) are reported as done or postponed. They do not block launch. US-12 applies only if SEL-3 is built.

## 2. Tests that must never fail

| # | Test |
|---|---|
| 1 | No public page or API answer contains a private field |
| 2 | No role can reach another role's functions, and no seller another seller's records |
| 3 | An expired or revoked check is not shown |
| 4 | A person cannot award KWELI Verified after performing any of its checks |
| 5 | Payment never changes a verification status |
| 6 | The audit log cannot be changed or deleted by the application |
| 7 | Changing an agreement does not change commission already recorded |

## 3. Quality

| Requirement | Measure | Evidence |
|---|---|---|
| NFR-1 Speed | LCP at or below 2.5 s on a mobile profile for home, search and property | Lighthouse report. Real visits confirm after launch |
| NFR-2 Availability | 99.5% monitoring in place | Alert test |
| NFR-3 Accessibility | No serious axe finding, keyboard check done | Report |
| NFR-4 Security | Checklist complete, no high finding | Signed checklist |
| NFR-5 Recovery | Restore completed within 8 hours | Rehearsal record |
| NFR-6 Mobile | Works at 360 px on a real low-cost phone | Screen recordings |
| NFR-7 Cost | First full month at or below USD 150, or an approved explanation | Azure bill |
| NFR-8 Expansion | An inactive test country can be added using data only | Test |

## 4. Business readiness

- [ ] L1 to L7, L9 and L10 answered in writing
- [ ] L8 answered before the first electronic agreement, or agreements signed on paper
- [ ] Terms, privacy notice and badge wording approved by a lawyer
- [ ] 50 published listings, each with seller check and document review
- [ ] A second approver appointed, or KWELI Verified switched off at launch
- [ ] Logo set delivered, without the cars strapline
- [ ] Follow-up routine at 7, 30 and 90 days assigned to a person
- [ ] Takedown rehearsed in under 10 minutes

## 5. Sign-off

| Review | Decision | Date |
|---|---|---|
| Business requirements | Approved by Eddie | 30 December 2026 |
| Technical architecture | Approved by Eddie | 30 December 2026 |
| Phase 0 may start | Yes | 30 December 2026 |
| MVP accepted | | |
