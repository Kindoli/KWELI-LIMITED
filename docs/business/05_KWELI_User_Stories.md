# 05. KWELI User Stories and Acceptance Criteria

Each story names the PRD requirements it satisfies. Criteria use Given / When / Then and become automated tests.

## Visitors and buyers

**US-01 Find property** (SRC-1, SRC-2, SRC-3, SRC-4). As a buyer, I want to search and filter, so that I see only what suits me.
- Given published and unpublished listings, when I search "Kira", then only published matches appear.
- Given I filter land under UGX 200m, when results load, then every result is land at or below 200m, and the page address reproduces the search.
- Given nothing matches, then I see how to widen the search and can save it.

**US-02 Browse by place** (SRC-5, SRC-6, SRC-7). As a buyer, I want to browse a location.
- Given Entebbe has listings, when I open its page, then I see them with the count.
- Given a promoted listing appears, then it carries the label "Featured".
- Given I reach the end of a listing, then up to four similar published properties are offered.

**US-03 Understand the checks** (VER-1, VER-8, SEL-4). As a diaspora buyer, I want to know what was checked.
- Given a listing with Documents Reviewed, when I open the badge, then I see what was checked, by which kind of professional, the date, the expiry and the limits.
- Given a check has expired, then its badge is not shown.
- Given any badge, then the standard limitation text is visible without an extra click on the listing page.
- Given a seller page, then no private phone, email, address or identity number appears in the page or the API.

**US-04 Enquire** (ENQ-1, ENQ-2, ENQ-8, NOT-1, NOT-4). As a buyer, I want to contact KWELI about a property.
- Given a published listing, when I submit valid details, then I receive a reference such as KW-ENQ-000123 on screen and by email.
- Then the seller and KWELI are notified within one minute, and the seller sees my message.
- Given my email is malformed, then the field explains the problem and nothing is sent.
- Given the enquiry is saved, then I may continue on WhatsApp with KWELI and the reference is included.

**US-05 Request a viewing** (ENQ-4). As a buyer, I want to visit, or have someone visit for me.
- Given an enquiry, when I propose up to three future dates, then staff can confirm one and I am notified.

**US-06 Keep track** (ENQ-3, ENQ-5, ENQ-6, NOT-2). As a buyer, I want my activity in one place.
- Given I am logged in, when I save a property, then it appears in Saved properties on any device.
- Given my enquiry changes status, then I see the change and its date.
- Given I enquired as a visitor with an email I later verify, then that enquiry appears in my account.

**US-07 Report a listing** (ENQ-7, ADM-6). As a visitor, I want to warn KWELI.
- Given a listing, when I report it as fraudulent, then reviewers see it at the top of the queue. The seller is not told who reported it.

## Accounts

**US-08 Join** (ACC-1, ACC-2, ACC-3). As a person, I want an account.
- Given a new email, when I register with a password of 12 or more characters and accept the terms, then my account exists and a link valid for 24 hours is sent.
- Given I enter a wrong phone code five times, then I must request a new one.

**US-09 Log in safely** (ACC-4, ACC-5, ACC-7).
- Given five failed logins for one account in 15 minutes, then further attempts are delayed.
- Given I ask to reset a password, then the answer is the same whether or not the email exists.
- Given I reset my password, then every existing session ends.
- Given I am staff without multi-factor login, then I can only reach the setup screen.

**US-10 Control my data** (ACC-9, SEO-3).
- Given I request deletion, then staff receive the request, and records that must be kept by law are listed to me.
- Given I decline analytics, then no analytics cookie is set.

## Sellers

**US-11 Become a seller** (SEL-1, SEL-2). 
- Given a verified email and phone, when I choose agency, then I am asked for business documents rather than only personal ones.
- Given I upload an executable renamed as PDF, then it is rejected.

**US-12 Work as a team** (SEL-3).
- Given I am an agency owner, when I add an agent, then the agent can manage only listings assigned to them and cannot change the team.

**US-13 Create a listing** (PRP-1, PRP-2, PRP-3, PRP-9, PRP-10).
- Given I choose land, then I am not asked for bedrooms.
- Given I leave halfway, then my draft is kept.
- Given I choose approximate location, then the exact coordinates never appear in the public page or the API.

**US-14 Submit** (PRP-4).
- Given four photographs, when I submit, then I am told one more is needed and taken to that step.
- Given everything is complete, then the status becomes Submitted and editing is locked.

**US-15 Keep it accurate** (PRP-5, PRP-6, PRP-7, PRP-8).
- Given a published listing, when I change its tenure, then it leaves public view, returns to review and property badges are suspended.
- Given 90 days pass, then the listing expires after reminders at 14 and 3 days.
- Given I withdraw a listing, then I must give a reason.

**US-16 Handle enquiries** (ENQ-3).
- Given an enquiry on my listing, then I can read it and update its status, but cannot see enquiries on other sellers' listings.

**US-17 Promote a listing** (MON-1, MON-3).
- Given a published listing, when I request promotion, then finance receives it and it is not featured until activated.
- Given a promotion runs, then I see its views and enquiries.

## Staff and partners

**US-18 Verify a seller** (SEL-5, VER-2, VER-3).
- Given submitted documents, when I complete the checklist and pass the seller, then the public status appears with an expiry date.
- Given a mandatory item is incomplete, then I cannot pass the check.

**US-19 Review documents** (VER-2, VER-3, VER-7).
- Given a document review, then I must enter the registry search date, the result and the limitations before passing.
- Given I revoke a status, then the badge disappears at once and the audit log records my reason.

**US-20 Inspect as a partner** (VER-4).
- Given I am a surveyor assigned to one inspection, then I see that property and no other private documents.
- Given my assignment closes, then my access to its documents ends.

**US-21 Award KWELI Verified** (VER-5, VER-6).
- Given all three checks are current, when I approve, then the badge appears only if I performed none of them.
- Given one check expires overnight, then KWELI Verified is gone by the morning.

**US-22 Publish** (ADM-2, MON-5).
- Given a listing with no active commission agreement, when I approve it, then publication is refused with the reason.
- Given I reject a listing, then a reason is required and sent to the seller.

**US-23 Manage promotions and payments** (MON-1, MON-2, MON-9).
- Given an unpaid promotion, when I try to activate it, then I must confirm the payment or record a waiver.

**US-24 Record a sale and its commission** (MON-4, MON-6, MON-7, MON-8, MON-10).
- Given 3% terms and a sale at UGX 350,000,000, when I complete the transaction, then commission due is UGX 10,500,000.
- Given 3% with a 5,000,000 minimum and a sale at 120,000,000, then commission due is 5,000,000.
- Given a payment of 4,000,000 against 10,500,000, then the balance is 6,500,000 and the status is Part paid.
- Given the agreement is changed later, then commission already recorded does not change.

**US-25 Run the platform** (ADM-1, ADM-3, ADM-4, ADM-5, ADM-7, ACC-6, ACC-8).
- Given I suspend a user, then their sessions end and their listings leave public view.
- Given a seller calls an administrator endpoint, then the answer is 403 and the attempt is logged.
- Given any staff change to a user, status, payment or commission, then the audit log shows who, what, when, before and after.

**US-26 Be found** (SEO-1, SEO-2, NOT-3).
- Given a published listing, then it is in the sitemap. When it is withdrawn, it leaves the sitemap.
- Given a phone verification, then SMS carries only the code and its expiry.
