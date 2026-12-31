# KWELI UI/UX Specification

Visual direction: **gold on deep green, as in the logo** [C11]. Screens call only endpoints defined in the [API Specification](KWELI_API_Specification.md).

## 1. Design idea

The logo sets a gold emblem on deep green. The website uses that as its *frame* (header, hero, footer, key moments) and puts listings on a light, warm surface, where photographs and long text read best. Gold marks what matters: the main action and verification. If everything is gold, nothing is.

**References, not templates:** full-width photography from luxury estate sites, clear search and filters from large portals. KWELI's own signature is the **check record**: a dated, plain-language account of what was checked, shown on every listing.

## 2. Design tokens

Green values were sampled from the supplied logo and adjusted for legibility. Contrast was calculated with the WCAG formula. AA needs 4.5 for normal text.

| Token | Value | Use |
|---|---|---|
| `green-950` | `#03170F` | Header, hero, footer |
| `green-900` | `#0B3A26` | Panels on dark, headings on light |
| `gold-500` | `#D4AF6A` | Main button, emblem, active badge |
| `champagne-300` | `#E8CC91` | Hover, fine lines, small text on dark |
| `bronze-700` | `#7A5A1E` | Gold-family text on light backgrounds |
| `ivory-50` | `#F7F6F2` | Page background |
| `white` | `#FFFFFF` | Cards |
| `ink-600` | `#5B6660` | Secondary text |
| `danger-700` | `#A32A2A` | Errors, always with words |

| Pair | Contrast | Verdict |
|---|---|---|
| Gold on green-950 | 8.95 | Pass |
| Champagne on green-950 | 11.89 | Pass |
| Gold on green-900 | 6.15 | Pass |
| green-950 text on a gold button | 8.95 | Pass |
| green-900 on ivory | 11.79 | Pass |
| bronze-700 on ivory | 5.87 | Pass |
| ink-600 on ivory | 5.53 | Pass |
| **Gold on ivory** | **1.92** | **Fail. Never use gold text on light backgrounds** |

**Type** [R]: *Cormorant Garamond* for large headings, echoing the logo's serif. *Inter* for everything else. Both are open source and served from KWELI's own site. Body text is 16 px or larger.

**Shape:** 4 px corners, thin lines, little shadow, 8 px spacing grid. No metallic gradients in the interface. They belong to the logo.

**Logo:** the supplied file is a square image with a green background, so it cannot sit in a header. Needed [R10]: vector emblem, horizontal emblem with wordmark, one-colour version, and a version without "Buy land, homes & luxury cars in Uganda", because cars are not on sale at launch. Until then Phase 1 uses "KWELI" set in type and a cropped emblem.

## 3. Badges

| Badge | Look | Never |
|---|---|---|
| Seller Verified | Outline, person icon | Beside the property's title. It belongs with the seller |
| Documents Reviewed | Outline, document icon | |
| Independently Inspected | Outline, location icon | |
| KWELI Verified | Solid gold with the emblem's star | When any of the three has expired |
| Featured | Plain text label in a different place and shape | Styled like a check |

Every badge opens a dialog: what was checked, by whom, when, valid until, what it does not mean. The limitation text sits under the badges at all times.

## 4. Shared behaviour

- **Navigation:** Land, Homes, How it works, Verification, List your property, account. On phones, a menu plus a permanent search button.
- **Loading:** skeletons after 200 ms. Buttons show progress and cannot be pressed twice.
- **Errors:** say what happened and what to do. Typed text is never lost. Unexpected errors show the request number.
- **Forms:** labels above fields, required fields marked, messages beside the field, focus moves to the first problem.
- **Accessibility:** full keyboard use, visible focus, 44 px touch targets, no meaning by colour alone, reduced motion respected.
- **Images:** 400, 800 and 1600 px versions, 3:2 frame, lazy below the first screen.
- **Money and size:** `UGX 180,000,000`, `25 decimals (1,012 m²)`.
- **Breakpoints:** 360, 768, 1024, 1280 px. Dashboards use a side menu from 1024 px.
- **Words:** plain and calm. "Documents reviewed on 1 March 2027", never "100% safe".

## 5. Screens

### 5.1 Public website

#### 1. Homepage (`/`)

| | |
|---|---|
| **Purpose** | Start a property search and establish trust |
| **User** | Everyone |
| **Layout** | Header; green hero with one large photograph, headline and search bar; featured; latest; popular locations; how checks work; seller call to action; footer |
| **Shows** | Wordmark, promise, up to 6 featured and 8 latest listings, popular places with counts, the four statuses in one line each |
| **Actions** | Search; open a listing; choose a place; learn about checks; List your property |
| **Fields and validation** | Land or Homes switch, location, maximum price |
| **Empty state** | No featured listings: the section is left out. Fewer than 4 latest: show what exists, never placeholders |
| **Loading state** | Server-rendered, so no spinner. Images fade over a neutral tone |
| **Error state** | If one section fails, it is left out and the rest stays |
| **Mobile** | Search bar stacks and is reachable without scrolling. Listing rows swipe |
| **API** | GET /properties/featured; GET /properties/latest; GET /locations; GET /reference |

#### 2. Browse all properties (`/properties`)

| | |
|---|---|
| **Purpose** | Narrow down to suitable listings |
| **User** | Buyers |
| **Layout** | Filters on the left, results in 3 columns, sort and count on top |
| **Shows** | Property cards, count, active filters as removable chips, up to 2 labelled featured results |
| **Actions** | Filter, sort, page, save property, save search |
| **Fields and validation** | Keyword, kind, category, district and place, price range, land size with unit, bedrooms, bathrooms, tenure, verification, amenities. Minimum must not exceed maximum |
| **Empty state** | 'No properties match.' Offers to remove the last filter, widen price, or save the search |
| **Loading state** | Cards become skeletons, filters stay usable |
| **Error state** | 'We could not load results. Try again.' Filters are kept |
| **Mobile** | Filters open as a full-height sheet with a 'Show 24 properties' button. One column |
| **API** | GET /properties; GET /reference; GET /locations; PUT /favourites/{property_id}; POST /saved-searches |

#### 3. Land listings (`/land`)

| | |
|---|---|
| **Purpose** | Find land, with land-specific help |
| **User** | Land buyers |
| **Layout** | As Browse, with a short guide to tenure above the results |
| **Shows** | Size in acres or decimals, tenure, access and services |
| **Actions** | As Browse |
| **Fields and validation** | As Browse, without bedrooms and bathrooms, with unit choice first |
| **Empty state** | As Browse |
| **Loading state** | As Browse |
| **Error state** | As Browse |
| **Mobile** | As Browse. Guide is folded |
| **API** | GET /properties; GET /reference; GET /locations |

#### 4. Luxury homes listings (`/homes/luxury`)

| | |
|---|---|
| **Purpose** | Present premium homes |
| **User** | High-income and diaspora buyers |
| **Layout** | Large lead photograph, then 2 wide columns |
| **Shows** | Large cards, rooms, floor area, setting |
| **Actions** | As Browse |
| **Fields and validation** | Location, price, bedrooms, amenities. All homes are at /homes with the same layout as Browse |
| **Empty state** | 'New luxury homes are being prepared.' Offers to save the search |
| **Loading state** | As Browse |
| **Error state** | As Browse |
| **Mobile** | One column, full-width photographs |
| **API** | GET /properties; GET /reference |

#### 5. Property detail (`/property/{slug}`)

| | |
|---|---|
| **Purpose** | Give enough honest information to enquire |
| **User** | Buyers |
| **Layout** | Gallery; title, price and place; badges with limits; facts; description; amenities; checks timeline; map; seller; similar. Enquiry panel stays visible on the right |
| **Shows** | All public fields, each badge with date and expiry, limitation text, reference |
| **Actions** | View gallery, open a badge, show map, enquire, save, share, report |
| **Fields and validation** | Enquiry: name, email, phone (optional), country, message of 10 to 3,000 characters, privacy acceptance. Viewing: type and up to 3 future times |
| **Empty state** | No badges: 'No checks are current for this property', not a blank |
| **Loading state** | Server-rendered. Map loads only on request |
| **Error state** | Withdrawn: '410, no longer available' with similar properties. A failed enquiry keeps the typed text |
| **Mobile** | Bar at the bottom with price and Enquire. Gallery swipes |
| **API** | GET /properties/{id}; GET /properties/{id}/similar; POST /enquiries; POST /enquiries/{id}/viewings; PUT /favourites/{property_id}; POST /properties/{id}/report |

#### 6. Seller profile page (`/sellers/{slug}`)

| | |
|---|---|
| **Purpose** | Show who is selling |
| **User** | Buyers |
| **Layout** | Header with name and badge, about, listings |
| **Shows** | Display name, category, badge with expiry, about, listings. No contact details |
| **Actions** | Open listings, enquire through a listing |
| **Fields and validation** | None |
| **Empty state** | 'No current listings' |
| **Loading state** | Skeleton |
| **Error state** | 404 page |
| **Mobile** | One column |
| **API** | GET /sellers/{id}; GET /sellers/{id}/listings |

#### 7. About KWELI (`/about`)

| | |
|---|---|
| **Purpose** | Explain who KWELI is |
| **User** | Everyone |
| **Layout** | Text with photography |
| **Shows** | Story, promise, what KWELI does and does not do. No invented partners or numbers |
| **Actions** | Browse, contact |
| **Fields and validation** | None |
| **Empty state** | Not applicable |
| **Loading state** | Static |
| **Error state** | Standard error page |
| **Mobile** | One column |
| **API** | None |

#### 8. How KWELI works (`/how-it-works`)

| | |
|---|---|
| **Purpose** | Remove uncertainty about the process |
| **User** | Buyers, sellers |
| **Layout** | Two tabs: buying, selling. Numbered steps |
| **Shows** | Steps, costs to sellers, that KWELI does not hold purchase money |
| **Actions** | Browse, register to sell |
| **Fields and validation** | None |
| **Empty state** | Not applicable |
| **Loading state** | Static |
| **Error state** | Standard error page |
| **Mobile** | Steps stack |
| **API** | None |

#### 9. KWELI verification and trust (`/verification`)

| | |
|---|---|
| **Purpose** | Define each status and its limits |
| **User** | Everyone |
| **Layout** | Four panels, then a comparison table, then advice |
| **Shows** | Meaning, what it does not mean, who performs it, validity, advice to use an advocate and surveyor |
| **Actions** | Browse verified listings, report a concern |
| **Fields and validation** | None |
| **Empty state** | Not applicable |
| **Loading state** | Static |
| **Error state** | Standard error page |
| **Mobile** | Table becomes cards |
| **API** | None |

#### 10. Contact us (`/contact`)

| | |
|---|---|
| **Purpose** | Reach a person |
| **User** | Everyone |
| **Layout** | Form beside contact details |
| **Shows** | KWELI phone, email and hours, once confirmed |
| **Actions** | Send message |
| **Fields and validation** | Name, email, topic, message of 10 to 3,000 characters |
| **Empty state** | Not applicable |
| **Loading state** | Button shows 'Sending' |
| **Error state** | Typed text is kept |
| **Mobile** | One column. Phone number can be tapped |
| **API** | POST /support-requests |

#### 11. FAQ (`/faq`)

| | |
|---|---|
| **Purpose** | Answer common questions |
| **User** | Everyone |
| **Layout** | Grouped questions that expand |
| **Shows** | Buying, selling, checks, payments, privacy |
| **Actions** | Expand, contact |
| **Fields and validation** | None |
| **Empty state** | Not applicable |
| **Loading state** | Static |
| **Error state** | Standard error page |
| **Mobile** | One column |
| **API** | None |

#### 12. Login (`/login`)

| | |
|---|---|
| **Purpose** | Enter an account |
| **User** | Returning users |
| **Layout** | Centred form |
| **Shows** | Form, link to reset |
| **Actions** | Log in, reset, register |
| **Fields and validation** | Email, password. Then a 6-digit code for staff and partners |
| **Empty state** | Not applicable |
| **Loading state** | Button shows 'Logging in' |
| **Error state** | 'Email or password is not correct.' Never says which |
| **Mobile** | Full width. Correct keyboards |
| **API** | POST /auth/login; POST /auth/mfa/verify; POST /auth/mfa/setup; POST /auth/forgot-password; POST /auth/reset-password |

#### 13. Registration (`/register`)

| | |
|---|---|
| **Purpose** | Create an account |
| **User** | New users |
| **Layout** | Centred form, then 'Check your email' |
| **Shows** | Buy or sell choice, form |
| **Actions** | Register, resend link |
| **Fields and validation** | Name, email, password of 12 or more characters, country, terms and privacy. Marketing is separate and unticked |
| **Empty state** | Not applicable |
| **Loading state** | Button shows 'Creating account' |
| **Error state** | Messages beside each field |
| **Mobile** | Full width |
| **API** | POST /auth/register; POST /auth/verify-email; POST /auth/verify-email/resend |

#### 14. Privacy policy (`/privacy`)

| | |
|---|---|
| **Purpose** | Meet legal duties in plain language |
| **User** | Everyone |
| **Layout** | Contents list beside text |
| **Shows** | Lawyer-approved text, version, date [L3, L4] |
| **Actions** | Jump to section, manage analytics choice |
| **Fields and validation** | None |
| **Empty state** | Not applicable |
| **Loading state** | Static |
| **Error state** | Standard error page |
| **Mobile** | Contents list folds |
| **API** | None |

#### 15. Terms and conditions (`/terms`)

| | |
|---|---|
| **Purpose** | State the rules |
| **User** | Everyone |
| **Layout** | As Privacy |
| **Shows** | Lawyer-approved text, version, date [L7] |
| **Actions** | Jump to section |
| **Fields and validation** | None |
| **Empty state** | Not applicable |
| **Loading state** | Static |
| **Error state** | Standard error page |
| **Mobile** | Contents list folds |
| **API** | None |

### 5.2 Buyer dashboard

#### 1. Buyer overview (`/account`)

| | |
|---|---|
| **Purpose** | See what needs attention |
| **User** | Buyer |
| **Layout** | Three short lists |
| **Shows** | Latest enquiry changes, saved properties, next viewing |
| **Actions** | Open any item, browse |
| **Fields and validation** | None |
| **Empty state** | 'Start by saving a property' with a link to browse |
| **Loading state** | Skeleton |
| **Error state** | Each list fails separately |
| **Mobile** | Lists stack. Navigation is a bottom bar |
| **API** | GET /auth/me; GET /enquiries; GET /favourites |

#### 2. My enquiries (`/account/enquiries`)

| | |
|---|---|
| **Purpose** | Follow enquiries |
| **User** | Buyer |
| **Layout** | List, with detail beside it |
| **Shows** | Reference, property, status in plain words, history, viewings |
| **Actions** | Ask for a viewing, cancel a viewing |
| **Fields and validation** | Viewing type and times |
| **Empty state** | 'You have not enquired yet' |
| **Loading state** | Skeleton |
| **Error state** | Try again |
| **Mobile** | List, then a separate detail page |
| **API** | GET /enquiries; GET /enquiries/{id}; POST /enquiries/{id}/viewings; PATCH /viewings/{id} |

#### 3. Saved properties (`/account/saved`)

| | |
|---|---|
| **Purpose** | Compare favourites |
| **User** | Buyer |
| **Layout** | Card grid |
| **Shows** | Cards. Unavailable ones are marked |
| **Actions** | Open, remove |
| **Fields and validation** | None |
| **Empty state** | 'Tap the heart on any property' |
| **Loading state** | Skeleton |
| **Error state** | Removal is undone if it fails |
| **Mobile** | One column |
| **API** | GET /favourites; DELETE /favourites/{property_id} |

#### 4. Saved searches (`/account/searches`)

| | |
|---|---|
| **Purpose** | Repeat a search |
| **User** | Buyer |
| **Layout** | List |
| **Shows** | Name, filters in words, alert setting |
| **Actions** | Run, rename, set alerts, delete |
| **Fields and validation** | Name up to 80 characters, alert frequency |
| **Empty state** | 'Save a search from the results page' |
| **Loading state** | Skeleton |
| **Error state** | Try again |
| **Mobile** | Actions in a menu |
| **API** | GET /saved-searches; PATCH /saved-searches/{id}; DELETE /saved-searches/{id} |

#### 5. Profile settings (`/account/settings`)

| | |
|---|---|
| **Purpose** | Control details, security and data |
| **User** | Any user |
| **Layout** | Sections: details, phone, password, multi-factor, privacy |
| **Shows** | Current details and verification |
| **Actions** | Save, verify phone, change password, ask for data or deletion |
| **Fields and validation** | Name 2 to 120 characters, phone in international format, passwords |
| **Empty state** | Not applicable |
| **Loading state** | Skeleton |
| **Error state** | Messages beside each field |
| **Mobile** | Sections stack |
| **API** | GET /users/me; PATCH /users/me; POST /auth/phone/send-code; POST /auth/phone/verify; POST /users/me/password; POST /auth/mfa/setup; POST /users/me/data-requests |

#### 6. Notifications (`/account/notifications`)

| | |
|---|---|
| **Purpose** | Catch up on events |
| **User** | Any user |
| **Layout** | Dated list |
| **Shows** | Title, short text, link, unread mark |
| **Actions** | Open, mark all read |
| **Fields and validation** | None |
| **Empty state** | 'You are up to date' |
| **Loading state** | Skeleton |
| **Error state** | Try again |
| **Mobile** | Full width |
| **API** | GET /users/me/notifications; POST /users/me/notifications/read |

### 5.3 Seller dashboard

#### 1. Seller overview (`/seller`)

| | |
|---|---|
| **Purpose** | Show what to do next |
| **User** | Seller member |
| **Layout** | Next-step panel, then figures, then recent enquiries |
| **Shows** | Verification status, listings by status, new enquiries, views |
| **Actions** | Continue set-up, create listing, open enquiry |
| **Fields and validation** | First visit: seller registration form with category, public name, legal name, contacts, and registration number for businesses |
| **Empty state** | A numbered set-up list: confirm email, confirm phone, create the seller profile. Until the figures exist in Phase 6, a seller with a profile goes straight to My listings |
| **Loading state** | Skeleton |
| **Error state** | Each panel fails separately |
| **Mobile** | Next-step panel first |
| **API** | GET /auth/me; POST /sellers/register; GET /properties/mine; GET /enquiries |

#### 2. Create new listing (`/seller/listings/new`)

| | |
|---|---|
| **Purpose** | Produce a complete listing without confusion |
| **User** | Seller member |
| **Layout** | Wizard: 1 Type, 2 Facts, 3 Location, 4 Price, 5 Photographs, 6 Ownership and documents, 7 Review |
| **Shows** | Progress, saved time, tips |
| **Actions** | Save, move between steps, upload, order photographs, submit |
| **Fields and validation** | PRD section 5. Fields follow the category. 5 to 30 photographs. Truth declaration to submit |
| **Empty state** | Not applicable |
| **Loading state** | Each file shows its own progress |
| **Error state** | A failed file can be retried alone. Submitting incomplete lists the missing items as links |
| **Mobile** | One question group per screen. Camera can be used directly |
| **API** | GET /reference; GET /districts; GET /locations; POST /properties; PATCH /properties/{id}; POST /uploads; POST /properties/{id}/images; PATCH /properties/{id}/images; POST /properties/{id}/documents; POST /properties/{id}/submit |

#### 3. My listings (`/seller/listings`)

| | |
|---|---|
| **Purpose** | Manage listings |
| **User** | Seller member |
| **Layout** | Rows with status tabs |
| **Shows** | Photograph, title, price, status, badges, views, expiry |
| **Actions** | Edit, pause, resume, under offer, sold, renew, withdraw, promote |
| **Fields and validation** | Reason to withdraw |
| **Empty state** | 'Create your first listing' |
| **Loading state** | Skeleton rows |
| **Error state** | Try again |
| **Mobile** | Rows become cards |
| **API** | GET /properties/mine; PATCH /properties/{id}/status; DELETE /properties/{id} |

#### 4. Edit listing (`/seller/listings/{id}`)

| | |
|---|---|
| **Purpose** | Correct a listing |
| **User** | Seller member with access |
| **Layout** | The wizard's own steps, with the state, reviewer's note and history on top |
| **Shows** | All fields, status history |
| **Actions** | Save, submit again |
| **Fields and validation** | As Create. A material change asks for confirmation, because the listing leaves public view |
| **Empty state** | Not applicable |
| **Loading state** | Skeleton |
| **Error state** | Locked while under review, with an explanation |
| **Mobile** | The steps wrap above the form |
| **API** | GET /properties/{id}/private; PATCH /properties/{id}; DELETE /properties/{id}/images/{image_id}; POST /properties/{id}/submit |

#### 5. Upload documents (`/seller/listings/{id}/documents`)

| | |
|---|---|
| **Purpose** | Provide evidence privately |
| **User** | Seller member with access |
| **Layout** | List by type, upload area, privacy note |
| **Shows** | Type, file name, date, scan result, who can see it |
| **Actions** | Upload, open, remove |
| **Fields and validation** | Type and file. PDF, JPEG or PNG, up to 15 MB |
| **Empty state** | List of what is normally needed |
| **Loading state** | Progress per file |
| **Error state** | Reason for refusal and how to fix it |
| **Mobile** | Camera or files |
| **API** | GET /properties/{id}/private; POST /uploads; POST /properties/{id}/documents; DELETE /properties/{id}/documents/{document_id}; GET /documents/{id}/download |

#### 6. Verification status (`/seller/verification`)

| | |
|---|---|
| **Purpose** | Show progress of checks |
| **User** | Seller member |
| **Layout** | Seller check on top, then each property |
| **Shows** | Status, date, expiry, what is needed |
| **Actions** | Upload documents, ask for a check |
| **Fields and validation** | Document type and file |
| **Empty state** | 'Send your documents to begin' |
| **Loading state** | Skeleton |
| **Error state** | Try again |
| **Mobile** | Cards |
| **API** | GET /verification; GET /verification/{id}; POST /verification/submit; GET /sellers/{id}/documents; POST /sellers/{id}/documents |

#### 7. Buyer enquiries (`/seller/enquiries`)

| | |
|---|---|
| **Purpose** | Respond to interest |
| **User** | Seller member |
| **Layout** | List, with detail beside it |
| **Shows** | Message, property, status. Contact details once introduced |
| **Actions** | Mark negotiating or lost |
| **Fields and validation** | Reason for lost |
| **Empty state** | 'No enquiries yet. Good photographs help' |
| **Loading state** | Skeleton |
| **Error state** | Try again |
| **Mobile** | List, then detail page |
| **API** | GET /enquiries; GET /enquiries/{id}; PATCH /enquiries/{id}/status |

#### 8. Featured listings (`/seller/featured`)

| | |
|---|---|
| **Purpose** | Ask for promotion and see results |
| **User** | Seller member |
| **Layout** | Current promotions, request form |
| **Shows** | Dates, price, status, views, enquiries. States that promotion does not affect verification |
| **Actions** | Request |
| **Fields and validation** | Published listing, start date, days |
| **Empty state** | 'Promote a published listing' |
| **Loading state** | Skeleton |
| **Error state** | 'All places are taken until' with a date |
| **Mobile** | Cards |
| **API** | GET /featured-listings; POST /featured-listings |

#### 9. Payment history (`/seller/payments`)

| | |
|---|---|
| **Purpose** | See what is owed and paid |
| **User** | Seller owner or manager |
| **Layout** | Commission summary, payments, invoices, agreements |
| **Shows** | Amount due, paid, balance, dates |
| **Actions** | Open details |
| **Fields and validation** | None |
| **Empty state** | 'No payments yet' |
| **Loading state** | Skeleton |
| **Error state** | Try again |
| **Mobile** | Cards with the balance first |
| **API** | GET /commissions; GET /payments; GET /invoices; GET /commission-agreements |

#### 10. Seller profile settings (`/seller/settings`)

| | |
|---|---|
| **Purpose** | Maintain the seller profile and team |
| **User** | Seller owner or manager |
| **Layout** | Sections: public profile, legal details, team |
| **Shows** | What the public sees beside what is private |
| **Actions** | Save, add or remove members |
| **Fields and validation** | Public name, about, contacts, legal details. Member email and permission. Warning that legal changes need a new check |
| **Empty state** | 'You are the only member' |
| **Loading state** | Skeleton |
| **Error state** | Messages beside each field |
| **Mobile** | Sections fold |
| **API** | GET /sellers/{id}/private; PATCH /sellers/{id}; GET /sellers/{id}/members; POST /sellers/{id}/members; DELETE /sellers/{id}/members/{user_id} |

### 5.4 Partner area

#### 1. My assignments and check (`/partner`)

| | |
|---|---|
| **Purpose** | Complete an assigned check |
| **User** | Partner |
| **Layout** | List, then a check page with checklist, evidence and findings |
| **Shows** | Only assigned properties and their needed documents |
| **Actions** | Complete items, add evidence, record visit, submit findings |
| **Fields and validation** | Checklist results, visit record, scope, findings, limitations |
| **Empty state** | 'No open assignments' |
| **Loading state** | Skeleton |
| **Error state** | Unsent findings are kept on the device |
| **Mobile** | Designed for a phone on site. Camera and position can be used |
| **API** | GET /verification; GET /verification/{id}; PATCH /verification/{id}/checklist; POST /verification/{id}/evidence; PUT /verification/{id}/inspection; PATCH /verification/{id}/review; GET /documents/{id}/download |

### 5.5 Administrator dashboard

#### 1. Admin overview (`/admin`)

| | |
|---|---|
| **Purpose** | Show today's work |
| **User** | Staff |
| **Layout** | Queue counts on top, then figures and trends |
| **Shows** | Dashboard object |
| **Actions** | Open a queue |
| **Fields and validation** | Date range |
| **Empty state** | 'All queues are clear' |
| **Loading state** | Skeleton |
| **Error state** | Each panel fails separately |
| **Mobile** | Queues only, figures below |
| **API** | GET /admin/dashboard |

#### 2. User management (`/admin/users`)

| | |
|---|---|
| **Purpose** | Manage access |
| **User** | Admin |
| **Layout** | Search, table, side panel |
| **Shows** | Name, email, roles, status, last login |
| **Actions** | Change roles, suspend, reinstate |
| **Fields and validation** | Reason, always |
| **Empty state** | 'No users match' |
| **Loading state** | Skeleton rows |
| **Error state** | The last administrator cannot be removed |
| **Mobile** | Cards |
| **API** | GET /admin/users; PATCH /admin/users/{id}; PATCH /admin/sellers/{id}/status |

#### 3. Seller verification (`/admin/sellers`)

| | |
|---|---|
| **Purpose** | Decide seller checks |
| **User** | Reviewer, admin |
| **Layout** | Queue, then documents beside the checklist |
| **Shows** | Seller details, documents, checklist, earlier checks |
| **Actions** | Open document, complete items, pass, ask, fail, revoke |
| **Fields and validation** | Outcomes, notes, scope, limitations, reason |
| **Empty state** | 'No sellers waiting' |
| **Loading state** | Skeleton |
| **Error state** | Pass is unavailable until mandatory items are done, with the reason shown |
| **Mobile** | Usable, but designed for a computer |
| **API** | GET /verification; GET /verification/{id}; PATCH /verification/{id}/checklist; PATCH /verification/{id}/review; GET /documents/{id}/download |

#### 4. Listing approval (`/admin/listings/pending`)

| | |
|---|---|
| **Purpose** | Decide what is published |
| **User** | Reviewer, admin |
| **Layout** | Queue, then a preview beside the approval panel |
| **Shows** | Public preview, private facts, seller check, agreement, changes since last approval |
| **Actions** | Approve, request changes, reject, waive agreement (admin) |
| **Fields and validation** | Reason of 10 to 1,000 characters |
| **Empty state** | 'No listings waiting' |
| **Loading state** | Skeleton |
| **Error state** | Shows exactly which condition is missing |
| **Mobile** | Computer first |
| **API** | GET /admin/properties/pending; GET /properties/{id}/private; PATCH /admin/properties/{id}/approve; PATCH /admin/properties/{id}/reject |

#### 5. Property document review (`/admin/checks`)

| | |
|---|---|
| **Purpose** | Run document reviews, inspections and KWELI Verified |
| **User** | Reviewer, admin |
| **Layout** | Queue with type tabs, then documents beside checklist and findings |
| **Shows** | Documents, search date, findings, red flag, partner, history |
| **Actions** | Assign, record, pass, fail, revoke, approve KWELI Verified |
| **Fields and validation** | Checklist, search date, scope, public summary, private notes, limitations |
| **Empty state** | 'No checks waiting' |
| **Loading state** | Skeleton |
| **Error state** | States which of the three checks is missing, or that you performed one of them |
| **Mobile** | Computer first |
| **API** | GET /verification; POST /verification/submit; GET /verification/{id}; PATCH /verification/{id}/assign; PATCH /verification/{id}/checklist; POST /verification/{id}/evidence; PUT /verification/{id}/inspection; PATCH /verification/{id}/review; GET /partners; POST /partners; PATCH /partners/{id} |

#### 6. Property management (`/admin/properties`)

| | |
|---|---|
| **Purpose** | Oversee every listing |
| **User** | Reviewer, admin |
| **Layout** | Filters and table. Second tab for public reports |
| **Shows** | All statuses, reports, holds |
| **Actions** | Pause, resume, withdraw, resolve report |
| **Fields and validation** | Reason, always |
| **Empty state** | 'No listings match' |
| **Loading state** | Skeleton rows |
| **Error state** | Try again |
| **Mobile** | Cards. Pause must work on a phone |
| **API** | GET /admin/properties; PATCH /properties/{id}/status; GET /admin/listing-reports; PATCH /admin/listing-reports/{id} |

#### 7. Enquiry management (`/admin/enquiries`)

| | |
|---|---|
| **Purpose** | Qualify and introduce buyers |
| **User** | Reviewer, admin |
| **Layout** | Follow-ups due on top, list, detail. Second tab for support |
| **Shows** | Contact details, history, next follow-up |
| **Actions** | Call, WhatsApp, mark introduced, confirm viewing, close |
| **Fields and validation** | Status, reason, viewing time and outcome |
| **Empty state** | 'No follow-ups due' |
| **Loading state** | Skeleton |
| **Error state** | Try again |
| **Mobile** | Fully usable on a phone |
| **API** | GET /enquiries; GET /enquiries/{id}; PATCH /enquiries/{id}/status; PATCH /viewings/{id}; GET /admin/support-requests; PATCH /admin/support-requests/{id} |

#### 8. Featured listings management (`/admin/featured`)

| | |
|---|---|
| **Purpose** | Run promotions |
| **User** | Finance, admin |
| **Layout** | Calendar of places, then table |
| **Shows** | Requests, active, ending soon, results |
| **Actions** | Set price and dates, activate, end, waive |
| **Fields and validation** | Price of zero or more, end after start, waiver reason |
| **Empty state** | 'No promotion requests' |
| **Loading state** | Skeleton |
| **Error state** | 'Confirm a payment or record a waiver first' |
| **Mobile** | Cards |
| **API** | GET /featured-listings; PATCH /featured-listings/{id}; POST /featured-listings/{id}/payment |

#### 9. Payment management (`/admin/payments`)

| | |
|---|---|
| **Purpose** | Record and confirm money received |
| **User** | Finance, admin |
| **Layout** | Pending first, then all. Second tab for invoices |
| **Shows** | Payer, purpose, amount, method, reference, evidence |
| **Actions** | Confirm, fail, refund, record invoice, issue, void |
| **Fields and validation** | Amount above zero, method, reference, date, tax rate |
| **Empty state** | 'Nothing to confirm' |
| **Loading state** | Skeleton rows |
| **Error state** | Duplicate reference is refused and links to the first |
| **Mobile** | Cards |
| **API** | GET /payments; PATCH /payments/{id}; GET /invoices; POST /invoices; PATCH /invoices/{id} |

#### 10. Commission management (`/admin/commissions`)

| | |
|---|---|
| **Purpose** | Follow agreements to collected commission |
| **User** | Finance, admin |
| **Layout** | Tabs: agreements, transactions, commissions |
| **Shows** | Terms, sale price, calculation shown step by step, due, paid, balance, overdue |
| **Actions** | Record agreement, open transaction, record sale, record payment, dispute, waive (admin) |
| **Fields and validation** | Type with matching amounts, due event, dates, signed file, prices |
| **Empty state** | 'Record your first agreement' |
| **Loading state** | Skeleton |
| **Error state** | Conflicts explained, for example that no agreement covered the introduction date |
| **Mobile** | Cards. Editing on a computer |
| **API** | POST /commission-agreements; GET /commission-agreements; PATCH /commission-agreements/{id}; POST /transactions; GET /transactions; PATCH /transactions/{id}; GET /commissions; PATCH /commissions/{id}; POST /commissions/{id}/payments |

#### 11. Reports and analytics (`/admin/reports`)

| | |
|---|---|
| **Purpose** | See performance |
| **User** | Finance, admin |
| **Layout** | Report choice, dates, chart, table |
| **Shows** | Listings, verification, enquiries, conversion, commission, featured |
| **Actions** | Change dates, export CSV |
| **Fields and validation** | Dates within 366 days |
| **Empty state** | 'No data in this period' |
| **Loading state** | Skeleton chart |
| **Error state** | Try again |
| **Mobile** | Table scrolls inside its own box |
| **API** | GET /admin/reports |

#### 12. Audit logs (`/admin/audit`)

| | |
|---|---|
| **Purpose** | Investigate who did what |
| **User** | Admin |
| **Layout** | Filters and table, with before and after |
| **Shows** | Time, person, action, record, reason |
| **Actions** | Filter, expand |
| **Fields and validation** | Person, record, action, dates |
| **Empty state** | 'No entries match' |
| **Loading state** | Skeleton rows |
| **Error state** | Try again |
| **Mobile** | Cards |
| **API** | GET /admin/audit-logs |

#### 13. System settings (`/admin/settings`)

| | |
|---|---|
| **Purpose** | Adjust operating rules |
| **User** | Admin |
| **Layout** | Grouped settings with explanations |
| **Shows** | Current value, last change |
| **Actions** | Change |
| **Fields and validation** | Value of the right type, reason |
| **Empty state** | Not applicable |
| **Loading state** | Skeleton |
| **Error state** | The old value stays |
| **Mobile** | One column |
| **API** | GET /admin/settings; PATCH /admin/settings/{key} |

**Supporting screens:** verify email, forgot password, reset password, multi-factor set-up, location page (`/locations/{slug}`, using `GET /locations/{slug}`), page not found, and service error. They use the patterns above.

## 6. User journeys

| Journey | Path | Target |
|---|---|---|
| Diaspora buyer | Search result → listing → badge → enquiry → WhatsApp or email → video viewing | Enquiry sent within 3 minutes of landing |
| Agent listing land | Register → verify → seller profile → documents → wizard → submit | Listing made in 15 minutes with photographs ready |
| Reviewer | Queue → documents and checklist → decision | Routine listing decided in 10 minutes |

## 7. Wireframes

### Homepage, computer

```text
┌──────────────────────────────────────────────────────────────────────┐
│ ◆ KWELI      Land   Homes   How it works   Verification     Log in   │ green-950
│                                               [ List your property ] │
├──────────────────────────────────────────────────────────────────────┤
│  (full-width property photograph, darkened towards the left)         │
│   Land and homes in Uganda.                                          │
│   Without Fear.                                                      │
│   See what was checked, by whom, and when.                           │
│   ┌────────────────────────────────────────────────────────────┐     │
│   │ (•) Land ( ) Homes │ Where?        │ Up to UGX │ [ Search ]│     │
│   └────────────────────────────────────────────────────────────┘     │
├──────────────────────────────────────────────────────────────────────┤
│  Featured                                                 View all → │ ivory
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐             │
│  │    photo      │  │    photo      │  │    photo      │             │
│  │ UGX 180,000,000 │ │ UGX …        │  │ UGX …         │             │
│  │ 25 decimals, Kira │             │  │               │             │
│  │ ▢ Documents Reviewed            │  │               │             │
│  └───────────────┘  └───────────────┘  └───────────────┘             │
│  Recently listed                                          View all → │
│  Popular places:  Kololo 6 │ Entebbe 9 │ Kira 11 │ Muyenga 4 │ …     │
├──────────────────────────────────────────────────────────────────────┤
│  What "checked" means                                                │ green-900
│  Seller Verified │ Documents Reviewed │ Inspected │ KWELI Verified   │
│  A check is not a guarantee of ownership.         [ Learn more ]     │
├──────────────────────────────────────────────────────────────────────┤
│  Selling land or a home?  Listing is free.      [ Start a listing ]  │
├──────────────────────────────────────────────────────────────────────┤
│  Footer: Buy · Sell · Verification · Contact · Privacy · Terms       │
└──────────────────────────────────────────────────────────────────────┘
```

### Property detail, computer and phone

```text
┌─────────────────────────────────────────────┐   ┌──────────────────┐
│ [ large photo            ][ photo ][ photo ]│   │ [ photo   1/12 ] │
│                          [ photo ][ +8     ]│   │ UGX 180,000,000  │
├──────────────────────────────┬──────────────┤   │ 25 decimals, Kira│
│ 25 decimals in Kira          │ UGX          │   │ ▢ Docs Reviewed  │
│ Kira Town, Wakiso  KW-P-0123 │ 180,000,000  │   │  1 Mar 2027      │
│                              │              │   │ Not a guarantee  │
│ ▢ Documents Reviewed         │ Name         │   │ of ownership.    │
│   1 Mar 2027, until 30 May   │ Email        │   ├──────────────────┤
│ Not a guarantee of ownership.│ Phone        │   │ Size  Tenure     │
│                              │ Message      │   │ Access  Water    │
│ Size · Tenure · Access       │ [ Enquire ]  │   │ Description …    │
│ Description                  │              │   │ Check record …   │
│ Check record                 │ ♡ Save       │   │ [ Show map ]     │
│ [ Show map ]                 │ ⚑ Report     │   ├──────────────────┤
│ Seller · Similar properties  │              │   │ 180m  [ Enquire ]│
└──────────────────────────────┴──────────────┘   └──────────────────┘
```

### Search results

```text
┌───────────────┬──────────────────────────────────────────────┐
│ Filters       │ 38 properties      Sort: Newest ▾  ♡ Save    │
│ ○ Land ○ Home │ [Kira ×] [Up to 200m ×]                      │
│ Location      │ ┌────────┐ ┌────────┐ ┌────────┐             │
│ Price         │ │ card   │ │ card   │ │ card   │             │
│ Size [dec ▾]  │ └────────┘ └────────┘ └────────┘             │
│ Tenure        │ ┌────────┐ ┌────────┐ ┌────────┐             │
│ ▢ Checks      │ └────────┘ └────────┘ └────────┘             │
│ Amenities     │              ‹ 1  2 ›                        │
└───────────────┴──────────────────────────────────────────────┘
```

### Listing wizard and review

```text
Seller, step 5 of 7                      Reviewer
┌──────────────────────────────────┐    ┌────────────────┬─────────────────┐
│ Type ✓ Facts ✓ Place ✓ Price ✓   │    │ Public preview │ Ready to publish│
│ ● Photographs   Documents  Review│    │                │ ✓ Complete      │
│ [ Add photographs ]  4 of 5      │    │                │ ✓ Seller check  │
│ [1 Cover][2][3][4]               │    │                │ ✗ No agreement  │
│ One more is needed.              │    │                │ [Request changes]│
│ Saved 10:42      [Back] [Next]   │    │                │ [Reject][Approve]│
└──────────────────────────────────┘    └────────────────┴─────────────────┘
```

## 8. Reference components

These show the intended pattern. They have not been run, and will be built and tested in Phases 1 and 4.

**Tokens** (`src/app/globals.css`, Tailwind 4 syntax)

```css
@import "tailwindcss";
@theme {
  --color-green-950: #03170f;
  --color-green-900: #0b3a26;
  --color-gold-500: #d4af6a;
  --color-champagne-300: #e8cc91;
  --color-bronze-700: #7a5a1e;
  --color-ivory-50: #f7f6f2;
  --color-ink-600: #5b6660;
  --color-danger-700: #a32a2a;
}
```

**Property card** (`src/features/properties/PropertyCard.tsx`). A Server Component: it only displays data, so no JavaScript is sent for it. `PropertyCardData` is a type, the shape the data must have.

```tsx
import Image from "next/image";
import Link from "next/link";
import type { PropertyCardData } from "@/lib/api-types";
import { formatArea, formatMoney } from "@/lib/format";
import { BadgeRow } from "@/features/verification/BadgeRow";

export function PropertyCard({ property }: { property: PropertyCardData }) {
  const facts = [
    formatArea(property.land_size_sqm, property.land_size_unit),
    property.bedrooms ? `${property.bedrooms} bedrooms` : null,
    property.tenure,
  ].filter(Boolean);

  return (
    <article className="relative overflow-hidden rounded border border-green-900/10 bg-white">
      <div className="relative aspect-[3/2] bg-green-900/5">
        {property.cover_image_url && (
          <Image src={property.cover_image_url} alt="" fill sizes="(min-width: 1024px) 33vw, 100vw" className="object-cover" />
        )}
        {property.is_featured && (
          <span className="absolute left-3 top-3 bg-white px-2 py-1 text-xs text-ink-600">Featured</span>
        )}
      </div>
      <div className="space-y-2 p-4">
        <p className="text-lg font-semibold text-green-900">{formatMoney(property.price, property.currency)}</p>
        <h3>
          <Link href={`/property/${property.slug}`} className="after:absolute after:inset-0">{property.title}</Link>
        </h3>
        <p className="text-sm text-ink-600">{property.location_label}</p>
        <p className="text-sm text-ink-600">{facts.join(" · ")}</p>
        <BadgeRow badges={property.badges} />
      </div>
    </article>
  );
}
```

**Badge row** (`src/features/verification/BadgeRow.tsx`). The seller's badge is left out here because it describes the seller, not the property.

```tsx
import type { Badges } from "@/lib/api-types";

export function BadgeRow({ badges }: { badges: Badges }) {
  if (badges.kweli_verified) {
    return <span className="inline-block bg-gold-500 px-2 py-1 text-xs font-semibold text-green-950">KWELI Verified</span>;
  }
  const labels = [
    badges.documents_reviewed && "Documents Reviewed",
    badges.independently_inspected && "Independently Inspected",
  ].filter(Boolean) as string[];
  if (labels.length === 0) return null;
  return (
    <ul className="flex flex-wrap gap-2">
      {labels.map((label) => (
        <li key={label} className="border border-bronze-700 px-2 py-1 text-xs text-bronze-700">{label}</li>
      ))}
    </ul>
  );
}
```
