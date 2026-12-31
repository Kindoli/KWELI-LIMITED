# KWELI API Specification

REST, JSON, one version: `/api/v1`. Derived from the [PRD](../business/04_KWELI_PRD.md) and matched to the [Database Design](KWELI_Database_Design.md). FastAPI will generate the live Swagger page from code. If code and this document differ, one of them is wrong and must be corrected in the same pull request.

## 1. Conventions

| Topic | Rule |
|---|---|
| Address | The browser calls the website's own domain. Next.js forwards `/api/v1` to the private API |
| Names | `snake_case`, the same as the database |
| Money | Text, never a number: `"180000000"`. JavaScript numbers can lose precision. Currency always accompanies it |
| Times | UTC, ISO 8601: `2027-03-01T08:30:00Z`. Dates: `2027-03-01` |
| Identifiers | UUIDs. People see references such as `KW-ENQ-000123` |
| Login | Session cookie. See System Architecture, section 5 |
| Writing requests | Must carry the header `X-KWELI-Request: 1` and an allowed `Origin`. This blocks cross-site forgery |
| Unknown fields | Rejected, so mistakes surface early |
| Versions | New optional fields may appear in v1. A breaking change needs v2, with v1 kept for 6 months |

**Access terms.** *Public*: anyone. *Signed in*: any active account. *Seller member*: belongs to that seller. Owners and managers reach all of its listings, agents only those they created or were assigned. *Staff*: reviewer, finance or admin with multi-factor login passed. Admin can do everything reviewer and finance can.

## 2. Errors

Every error has the same form. `code` is for programs, `message` for people, `request_id` for finding the log entry.

```json
{"error": {"code": "validation_error", "message": "Some fields need attention.", "fields": {"email": "Enter a valid email address."}, "request_id": "req_7c1f"}}
```

| Status | Code | When |
|---|---|---|
| 400 | `bad_request` or specific | The request cannot be used |
| 401 | `not_authenticated` | No valid session |
| 403 | `forbidden`, `mfa_required`, `csrf_failed` | Signed in, not allowed |
| 404 | `not_found` | Missing, or belongs to someone else |
| 405 | `method_not_allowed` | The address exists, the action does not |
| 409 | `mfa_already_enabled` or specific | Conflicts with the current state |
| 422 | `validation_error` or specific | A field is wrong |
| 429 | `rate_limited` | Too many requests. See `Retry-After` |
| 503 | `database_unavailable` | The readiness check cannot reach the database |
| 500 | `internal_error` | Our fault. No technical detail is shown |

## 3. Searching properties

`GET /properties?kind=land&location=kira-town&price_max=200000000&sort=price_asc&page=1`

| Parameter | Meaning | Validation |
|---|---|---|
| `q` | Keywords | 2 to 100 characters |
| `kind` | `land` or `home` | |
| `category` | Category code, may repeat | From `/reference` |
| `district`, `location` | Slug, may repeat | |
| `price_min`, `price_max`, `currency` | Price range | Zero or more, min not above max. Currency `UGX` by default |
| `land_min_sqm`, `land_max_sqm` | Land size | The site converts from acres or decimals |
| `bedrooms_min`, `bathrooms_min` | Homes | 0 to 50 |
| `tenure` | May repeat | One of four |
| `status` | `seller_verified`, `documents_reviewed`, `independently_inspected`, `kweli_verified`. May repeat, all must hold | |
| `amenities` | May repeat, all must hold | |
| `is_luxury` | `true` | |
| `sort` | `relevance` (default with `q`), `newest` (default without), `price_asc`, `price_desc`, `size_asc`, `size_desc` | |

Only published listings appear. A price filter compares listings in the chosen currency only. Several districts or places widen each other, and together a district and a place narrow the result. In `q`, "land", "home" and "house" choose the kind, and a reference such as `KW-P-000123` finds that listing. An unknown parameter is refused.

## 4. Pagination and sorting

`page` from 1 to 50, `page_size` 1 to 60, default 24. Lists return `items`, `page`, `page_size` and `total`. Ties are broken by `id`, so nothing repeats or disappears between pages. Dashboard lists are newest first unless stated.

## 5. Rate limits and validation

| Group | Limit |
|---|---|
| Login | 5 attempts per account in 15 minutes, forgotten after a success. 100 per address in 15 minutes |
| Registration | 5 an hour per email, 20 an hour per address |
| Password reset | 3 an hour per email, 20 an hour per address |
| Two-step codes | 5 attempts per user in 15 minutes |
| SMS codes | 3 an hour per user, 10 a day per number, and a site-wide daily ceiling |
| Enquiries, support | 5 an hour per address |
| Search and reading | 120 a minute per address |
| Everything else when signed in | 60 a minute per user |

Address limits are generous because mobile networks place many customers behind one address. Counters for login, codes and enquiries are kept in PostgreSQL so they hold across copies of the API. Reading limits are kept in memory per copy, which is approximate and sufficient.

Text is trimmed, limited in length, and shown as text, never as HTML. Phones use international format. Prices must be above zero and below 10^16.

## 6. Shared objects

Each is shown once. Endpoint examples use the object's name, or its first fields, instead of repeating it.

**User**: Returned only to the user and to administrators.

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "email": "amina@example.com", "full_name": "Amina K", "phone": "+256700000000", "country_code": "UG", "roles": ["buyer"], "email_verified": true, "phone_verified": false, "mfa_enabled": false, "wants_to_sell": false, "status": "active"}
```

**SellerPublic**: Never contains legal name, contact details, licence or tax numbers.

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "slug": "sample-agency", "display_name": "Sample Agency", "category": "agency", "bio": "...", "logo_url": null, "seller_verified": true, "verified_until": "2027-12-30", "active_listings": 12}
```

**SellerPrivate**: For the seller's own members and staff.

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "slug": "sample-agency", "display_name": "Sample Agency", "category": "agency", "bio": "...", "legal_name": "Sample Agency Ltd", "registration_number": null, "tax_identifier": null, "licence_number": null, "licence_authority": null, "licence_expires_on": null, "country_code": "UG", "contact_email": "owner@example.com", "contact_phone": "+256700000000", "status": "active", "seller_verified": false, "my_permission": "owner"}
```

**Member**

```json
{"user_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "full_name": "Brian O", "email": "brian@example.com", "permission": "agent"}
```

**Document**: Contains no address for the file. Use the download endpoint.

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "document_type": "certificate_of_title", "original_filename": "title.pdf", "content_type": "application/pdf", "size_bytes": 482113, "scan_status": "clean", "created_at": "2027-03-01T08:30:00Z"}
```

**PropertyCard**: Used in every list.

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "reference": "KW-P-000123", "slug": "25-decimals-kira-000123", "title": "25 decimals in Kira", "kind": "land", "category": "residential_land", "price": "180000000", "currency": "UGX", "location_label": "Kira Town, Wakiso", "land_size_sqm": "1011.71", "land_size_unit": "decimal", "bedrooms": null, "bathrooms": null, "tenure": "mailo", "cover_image_url": "https://images.example.com/a-800.webp", "badges": {"seller_verified": true, "documents_reviewed": true, "independently_inspected": false, "kweli_verified": false}, "is_featured": false, "status": "published", "published_at": "2027-03-01T08:30:00Z"}
```

**PropertyDetail**: Public. Never contains address_private, exact coordinates (unless allowed), title reference, or the details typed about encumbrances and occupants.

```json
{"...": "all PropertyCard fields", "description": "...", "is_negotiable": true, "lease_years_remaining": null, "floor_area_sqm": null, "year_built": null, "condition": null, "has_title": true, "encumbrances_declared": false, "occupants_declared": false, "features": [{"label": "Frontage", "value": "30 m"}], "amenities": [{"code": "electricity", "name": "Grid electricity", "applies_to": "both"}], "category_name": "Residential land", "images": [{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "url_400": "...", "url_800": "...", "url_1600": "...", "alt_text": "Plot from the road", "width": 1600, "height": 1067}], "map": {"latitude": "0.401", "longitude": "32.637", "is_exact": false}, "seller": {"slug": "sample-agency", "display_name": "Sample Agency", "category": "agency", "seller_verified": true}, "checks": [{"type": "document_review", "summary": "Documents matched the registry search", "performed_by_kind": "KWELI reviewer", "performed_on": "2027-03-01", "valid_until": "2027-05-30", "limitations": "Not a guarantee of ownership"}]}
```

**PropertyPrivate**: For the seller's members with permission, and staff. `land_size` is in the seller's own unit. `missing_items` holds a sentence for each gap.

```json
{"...": "all PropertyDetail fields", "seller_id": "...", "category_code": "residential_land", "land_size": "25.000", "title_reference": "stored encrypted", "no_title_reason": null, "encumbrance_details": null, "occupant_details": null, "location": {"district": "wakiso", "place": "kira-town", "address": "...", "latitude": "0.397000", "longitude": "32.640000", "show_exact": false}, "amenities": ["electricity"], "documents": [{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "document_type": "certificate_of_title", "scan_status": "clean"}], "missing_items": [{"code": "images", "message": "Add 2 more photographs."}], "staff_hold": false, "expires_at": null, "status_history": [{"from_status": null, "to_status": "draft", "reason": null, "changed_at": "2027-03-01T08:30:00Z"}]}
```

**Image**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "url_400": "...", "url_800": "...", "url_1600": "...", "alt_text": "Front view", "sort_order": 0, "is_cover": true}
```

**Enquiry**: For sellers, buyer.email and buyer.phone are null until introduced_at is set.

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "reference": "KW-ENQ-000123", "property": {"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "title": "25 decimals in Kira", "slug": "25-decimals-kira-000123"}, "message": "Is this still available?", "status": "introduced", "introduced_at": "2027-03-01T08:30:00Z", "buyer": {"name": "Amina K", "email": "amina@example.com", "phone": "+447700900000", "country_code": "GB"}, "viewings": [], "history": [{"from_status": "new", "to_status": "contacted", "changed_at": "2027-03-01T08:30:00Z"}], "created_at": "2027-03-01T08:30:00Z"}
```

**Viewing**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "viewing_type": "video", "proposed_times": ["2027-03-05T07:00:00Z"], "confirmed_time": null, "status": "requested"}
```

**SavedSearch**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "name": "Land in Kira", "filters": {"kind": "land", "location": "kira-town", "price_max": "200000000"}, "alert_frequency": "none"}
```

**SellerCheck**: Sellers see status, limitations and valid_until only.

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "seller_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "status": "in_review", "performed_by": null, "performed_at": null, "scope_checked": null, "result_notes": null, "limitations": null, "valid_until": null, "checklist": [{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "item_code": "id_match", "item_text": "Name and photograph match", "is_mandatory": true, "outcome": "pending", "notes": null}]}
```

**Check**: Partners see assigned checks. Sellers see status, public_summary, limitations and valid_until only.

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "check_type": "document_review", "status": "in_review", "assigned_to": null, "partner_id": null, "performed_by": null, "performed_at": null, "accepted_by": null, "registry_search_date": null, "scope_checked": null, "result_notes": null, "public_summary": null, "limitations": null, "has_open_red_flag": false, "valid_until": null, "checklist": [], "evidence": [], "inspection": null}
```

**Partner**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "name": "(partner name)", "profession": "surveyor", "registration_body": null, "registration_number": null, "is_active": false}
```

**Featured**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "starts_at": "2027-03-01T08:30:00Z", "ends_at": "2027-03-31T08:30:00Z", "agreed_price": "150000", "currency": "UGX", "status": "awaiting_payment", "views": 0, "enquiries": 0}
```

**Payment**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_record_id": null, "featured_listing_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "invoice_id": null, "amount": "150000", "currency": "UGX", "method": "mobile_money", "provider": "manual", "provider_reference": "ABC123", "status": "pending", "paid_at": "2027-03-01T08:30:00Z", "confirmed_at": null}
```

**Agreement**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "seller_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": null, "commission_type": "percentage", "percentage": "3.000", "fixed_amount": null, "minimum_amount": null, "currency": "UGX", "due_event": "sale_agreement_signed", "introduction_months": 12, "tax_inclusive": false, "signed_on": "2027-02-20", "starts_on": "2027-02-20", "ends_on": null, "status": "active"}
```

**Transaction**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "reference": "KW-T-000045", "property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "seller_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "enquiry_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_agreement_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "status": "completed", "expected_price": "350000000", "sale_price": "350000000", "currency": "UGX", "agreement_signed_on": "2027-04-02", "completed_on": "2027-05-10"}
```

**Commission**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "transaction_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_agreement_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "terms_snapshot": {"type": "percentage", "percentage": "3.000"}, "expected_amount": "10500000", "due_amount": "10500000", "paid_amount": "4000000", "balance": "6500000", "currency": "UGX", "status": "part_paid", "due_on": "2027-04-16"}
```

**Invoice**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "invoice_number": "KW-INV-2027-0001", "seller_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_record_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "featured_listing_id": null, "subtotal": "10500000", "tax_rate": "0", "tax_amount": "0", "total": "10500000", "currency": "UGX", "fiscal_reference": null, "status": "issued", "issued_on": "2027-04-02", "due_on": "2027-04-16"}
```

**Notification**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "template": "enquiry_received", "title": "New enquiry", "body": "KW-ENQ-000123", "link": "/seller/enquiries", "read_at": null, "created_at": "2027-03-01T08:30:00Z"}
```

**ListingReport**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "reason": "fraud", "details": "...", "status": "open", "resolution": null, "created_at": "2027-03-01T08:30:00Z"}
```

**Support**

```json
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "topic": "general", "name": "Amina K", "email": "amina@example.com", "message": "...", "status": "open", "created_at": "2027-03-01T08:30:00Z"}
```

**AuditEntry**

```json
{"id": 991, "occurred_at": "2027-03-01T08:30:00Z", "actor_user_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "actor_role": "finance", "action": "payment.confirm", "entity_type": "payment_records", "entity_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "before_data": {"status": "pending"}, "after_data": {"status": "confirmed"}, "reason": null}
```

**Dashboard**: verified_listings counts listings holding KWELI Verified. Money is shown per currency.

```json
{"queues": {"seller_checks": 3, "listings_submitted": 5, "property_checks": 4, "reports_open": 1, "follow_ups_due": 6, "featured_requests": 2}, "totals": {"properties": 80, "active_listings": 52, "verified_listings": 40, "sellers": 18, "buyers": 310, "enquiries": 95, "viewings": 14, "completed_transactions": 2}, "money": {"commission_due": "21000000", "commission_collected": "10500000", "featured_revenue": "600000", "currency": "UGX"}, "conversion": {"enquiry_to_viewing": "0.147", "viewing_to_sale": "0.143"}}
```

## 7. Endpoints

113 endpoints. All paths start with `/api/v1`. A question mark marks an optional field. Every endpoint can also return the general errors in section 2.

### 7.1 Authentication

#### `POST /auth/register`

Create an account.

- **Access:** Public
- **Body:** email, password, full_name, country_code?, accept_terms_version, accept_privacy_version, marketing?, wants_to_sell?
- **Success:** 202, no body
- **Rules:** The answer is the same when the email already has an account. Its owner gets an email instead. Does not log in. Password 12 to 128 characters and not in a common-password list. Current document versions required
- **Specific errors:** 400 invalid_document_version; 429

```json
// request
{"email": "amina@example.com", "password": "a long private phrase", "full_name": "Amina K", "accept_terms_version": "2027-01", "accept_privacy_version": "2027-01"}
```

#### `POST /auth/login`

Start a session.

- **Access:** Public
- **Body:** email, password
- **Success:** 200, {user, mfa_required}
- **Rules:** Sets the session cookie. Same answer for unknown email and wrong password
- **Specific errors:** 401 invalid_credentials; 403 account_suspended; 429

```json
// request
{"email": "amina@example.com", "password": "a long private phrase"}
// response
{"user": "User", "mfa_required": false}
```

#### `POST /auth/logout`

End this session.

- **Access:** Signed in
- **Success:** 204, no body

#### `POST /auth/refresh`

Replace the session value and extend it.

- **Access:** Signed in
- **Success:** 200, {expires_at}
- **Rules:** Cannot pass the absolute limit
- **Specific errors:** 401 not_authenticated

```json
// response
{"expires_at": "2027-03-01T08:30:00Z"}
```

#### `POST /auth/forgot-password`

Send a reset link.

- **Access:** Public
- **Body:** email
- **Success:** 202, no body
- **Rules:** Always 202
- **Specific errors:** 429

```json
// request
{"email": "amina@example.com"}
```

#### `POST /auth/reset-password`

Set a new password and end all sessions.

- **Access:** Public
- **Body:** token, new_password
- **Success:** 204, no body
- **Rules:** Token single use, valid 60 minutes
- **Specific errors:** 400 invalid_token

```json
// request
{"token": "...", "new_password": "another long phrase"}
```

#### `GET /auth/me`

Current user, roles and seller memberships.

- **Access:** Signed in
- **Success:** 200, {user, sellers}

```json
// response
{"user": "User", "sellers": [{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "display_name": "Sample Agency", "permission": "owner"}]}
```

#### `POST /auth/verify-email`

Confirm an email address.

- **Access:** Public
- **Body:** token
- **Success:** 204, no body
- **Rules:** Single use, valid 24 hours. Links earlier guest enquiries with the same email to the account (from Phase 8)
- **Specific errors:** 400 invalid_token

```json
// request
{"token": "..."}
```

#### `POST /auth/verify-email/resend`

Send the email link again.

- **Access:** Signed in
- **Success:** 202, no body
- **Rules:** At most 3 an hour
- **Specific errors:** 429

#### `POST /auth/phone/send-code`

Text a one-time code.

- **Access:** Signed in
- **Body:** phone
- **Success:** 202, no body
- **Rules:** International format. 3 an hour per user, 10 a day per number
- **Specific errors:** 429

```json
// request
{"phone": "+256700000000"}
```

#### `POST /auth/phone/verify`

Confirm the code.

- **Access:** Signed in
- **Body:** code
- **Success:** 204, no body
- **Rules:** 6 digits, valid 10 minutes, 5 attempts
- **Specific errors:** 400 invalid_code

```json
// request
{"code": "123456"}
```

#### `POST /auth/mfa/setup`

Start multi-factor login.

- **Access:** Signed in
- **Success:** 200, {secret, otpauth_uri}
- **Rules:** The secret can be asked for again until the first correct code. After that, only an administrator can reset it. Open to a session that has passed only the password
- **Specific errors:** 409 mfa_already_enabled

```json
// response
{"secret": "...", "otpauth_uri": "otpauth://totp/..."}
```

#### `POST /auth/mfa/verify`

Finish set-up, or the second login step.

- **Access:** Signed in
- **Body:** code
- **Success:** 200, {mfa_passed}
- **Rules:** 6-digit time-based code. Each code works once. Replaces the session value. Finishing set-up ends other sessions
- **Specific errors:** 400 invalid_code; 429

```json
// request
{"code": "123456"}
// response
{"mfa_passed": true}
```

### 7.2 Users and privacy

#### `GET /users/me`

Read my profile.

- **Access:** Signed in
- **Success:** 200, User

```json
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "email": "amina@example.com", "full_name": "Amina K", "phone": "+256700000000", "...": "rest of User"}
```

#### `PATCH /users/me`

Change my profile.

- **Access:** Signed in
- **Body:** full_name?, phone?, country_code?
- **Success:** 200, User
- **Rules:** Changing the phone clears its verification

```json
// request
{"full_name": "Amina Kato"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "email": "amina@example.com", "full_name": "Amina K", "phone": "+256700000000", "...": "rest of User"}
```

#### `POST /users/me/password`

Change my password.

- **Access:** Signed in
- **Body:** current_password, new_password
- **Success:** 204, no body
- **Rules:** Ends other sessions
- **Specific errors:** 400 invalid_credentials

```json
// request
{"current_password": "...", "new_password": "another long phrase"}
```

#### `POST /users/me/data-requests`

Ask for a copy or deletion of my data.

- **Access:** Signed in
- **Body:** request_type, details?
- **Success:** 201, Support
- **Rules:** request_type: data_access or data_deletion

```json
// request
{"request_type": "data_access"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "topic": "general", "name": "Amina K", "email": "amina@example.com", "...": "rest of Support"}
```

#### `GET /users/me/notifications`

My notifications.

- **Access:** Signed in
- **Query:** unread_only?
- **Success:** 200, Page of Notification

```json
// response
{"items": ["Notification"], "page": 1, "page_size": 24, "total": 1}
```

#### `POST /users/me/notifications/read`

Mark notifications read.

- **Access:** Signed in
- **Body:** ids, or all
- **Success:** 204, no body

```json
// request
{"all": true}
```

### 7.3 Sellers

#### `POST /sellers/register`

Create a seller profile.

- **Access:** Signed in
- **Body:** category, display_name, legal_name, contact_email, contact_phone, country_code, bio?, registration_number?, tax_identifier?, licence_number?, licence_authority?, licence_expires_on?
- **Success:** 201, SellerPrivate
- **Rules:** Email and phone verified first. Adds the seller role and makes the caller owner. registration_number required for agency and developer
- **Specific errors:** 403 verification_required

```json
// request
{"category": "agency", "display_name": "Sample Agency", "legal_name": "Sample Agency Ltd", "registration_number": "(number)", "contact_email": "owner@example.com", "contact_phone": "+256700000000", "country_code": "UG"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "slug": "sample-agency", "display_name": "Sample Agency", "category": "agency", "...": "rest of SellerPrivate"}
```

#### `GET /sellers/{id}`

Public seller page. Accepts id or slug.

- **Access:** Public
- **Success:** 200, SellerPublic
- **Specific errors:** 404

```json
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "slug": "sample-agency", "display_name": "Sample Agency", "category": "agency", "...": "rest of SellerPublic"}
```

#### `GET /sellers/{id}/private`

Full profile.

- **Access:** Seller member or staff
- **Success:** 200, SellerPrivate
- **Specific errors:** 404

```json
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "slug": "sample-agency", "display_name": "Sample Agency", "category": "agency", "...": "rest of SellerPrivate"}
```

#### `PATCH /sellers/{id}`

Change the profile.

- **Access:** Seller owner or manager
- **Body:** Any SellerPrivate profile field
- **Success:** 200, SellerPrivate
- **Rules:** Changing legal_name, category or registration_number revokes Seller Verified and opens a new check
- **Specific errors:** 403

```json
// request
{"bio": "New text"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "slug": "sample-agency", "display_name": "Sample Agency", "category": "agency", "...": "rest of SellerPrivate"}
```

#### `GET /sellers/{id}/listings`

Published listings of a seller.

- **Access:** Public
- **Success:** 200, Page of PropertyCard

```json
// response
{"items": ["PropertyCard"], "page": 1, "page_size": 24, "total": 1, "featured": ["PropertyCard"]}
```

#### `GET /sellers/{id}/documents`

List private documents.

- **Access:** Seller owner or manager, reviewer, admin
- **Success:** 200, List of Document
- **Specific errors:** 404

```json
// response
["Document"]
```

#### `POST /sellers/{id}/documents`

Attach an uploaded document.

- **Access:** Seller owner or manager
- **Body:** upload_key, document_type
- **Success:** 201, Document
- **Rules:** PDF, JPEG or PNG, up to 15 MB
- **Specific errors:** 422 invalid_file

```json
// request
{"upload_key": "...", "document_type": "national_id"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "document_type": "certificate_of_title", "original_filename": "title.pdf", "content_type": "application/pdf", "...": "rest of Document"}
```

#### `GET /sellers/{id}/members`

List the team.

- **Access:** Seller member
- **Success:** 200, List of Member

```json
// response
["Member"]
```

#### `POST /sellers/{id}/members`

Add a registered user.

- **Access:** Seller owner
- **Body:** email, permission
- **Success:** 201, Member
- **Rules:** The user must have a verified email
- **Specific errors:** 404 user_not_found; 409 already_member

```json
// request
{"email": "brian@example.com", "permission": "agent"}
// response
{"user_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "full_name": "Brian O", "email": "brian@example.com", "permission": "agent", "...": "rest of Member"}
```

#### `DELETE /sellers/{id}/members/{user_id}`

Remove a member.

- **Access:** Seller owner
- **Success:** 204, no body
- **Rules:** The last owner cannot be removed
- **Specific errors:** 409 last_owner

### 7.4 Geography and reference

#### `GET /locations`

Places for search and forms, popular ones first.

- **Access:** Public
- **Query:** country?, district?, q?, popular?
- **Success:** 200, List of locations

```json
// response
[{"id": 15, "name": "Kira Town", "slug": "kira-town", "district": "Wakiso", "is_popular": true, "listing_count": 9}]
```

#### `GET /districts`

Districts for forms.

- **Access:** Public
- **Success:** 200, List of {name, slug}

```json
// response
[{"name": "Wakiso", "slug": "wakiso"}]
```

#### `GET /locations/{slug}`

Location page data.

- **Access:** Public
- **Success:** 200, {location, listing_count, typical_kinds}
- **Specific errors:** 404

```json
// response
{"location": {"name": "Kira Town", "slug": "kira-town", "district": "Wakiso", "intro_text": "..."}, "listing_count": 9, "typical_kinds": ["land", "home"]}
```

#### `GET /reference`

Categories, amenities, tenures, units, limits and document versions.

- **Access:** Public
- **Success:** 200, {categories, amenities, tenures, units, limits, document_versions}
- **Rules:** Cached for one hour

```json
// response
{"categories": [{"code": "villa", "name": "Villa", "kind": "home"}], "amenities": [{"code": "water", "name": "Piped water", "applies_to": "both"}], "tenures": ["mailo", "freehold", "leasehold", "customary"], "units": ["acre", "decimal", "sqm", "hectare"], "limits": {"min_images": 5, "max_images": 30}, "document_versions": {"terms": "2027-01", "privacy": "2027-01"}}
```

`document_versions` says `draft` until a lawyer has approved the texts.

### 7.5 Uploads

#### `POST /uploads`

Get a short-lived upload link.

- **Access:** Signed in
- **Body:** purpose, content_type, size_bytes
- **Success:** 201, {upload_key, upload_url, expires_at}
- **Rules:** purpose: property_image, property_document, seller_document, evidence, agreement or payment. Link lasts 10 minutes. The key works only for the user who asked. The browser sends the file with `PUT` and the header `x-ms-blob-type: BlockBlob`. 200 links an hour
- **Specific errors:** 413 file_too_large; 422 invalid_file

```json
// request
{"purpose": "property_image", "content_type": "image/jpeg", "size_bytes": 2400000}
// response
{"upload_key": "...", "upload_url": "https://...", "expires_at": "2027-03-01T08:30:00Z"}
```

#### `GET /documents/{id}/download`

Open a private document.

- **Access:** Owner with permission, assigned partner, reviewer, admin
- **Success:** 200, {url, expires_at}
- **Rules:** Link lasts 5 minutes. Audited. Refused until the scan is clean
- **Specific errors:** 404; 409 scan_pending

```json
// response
{"url": "https://...", "expires_at": "2027-03-01T08:30:00Z"}
```

### 7.6 Properties

#### `GET /properties`

Search published listings.

- **Access:** Public
- **Query:** See section 3
- **Success:** 200, Page of PropertyCard
- **Rules:** Also returns up to 2 matching items in `featured`, in random order. They may also be in `items`

```json
// response
{"items": ["PropertyCard"], "page": 1, "page_size": 24, "total": 1}
```

#### `GET /properties/featured`

Active featured listings.

- **Access:** Public
- **Query:** limit?
- **Success:** 200, List of PropertyCard
- **Rules:** limit 1 to 12

```json
// response
["PropertyCard"]
```

#### `GET /properties/latest`

Newest listings.

- **Access:** Public
- **Query:** limit?
- **Success:** 200, List of PropertyCard
- **Rules:** limit 1 to 24

```json
// response
["PropertyCard"]
```

#### `GET /properties/mine`

My sellers' listings, any status.

- **Access:** Seller member
- **Query:** status?, page?
- **Success:** 200, Page of ListingItem: a shorter card for the seller, where title, slug and price may still be null

```json
// response
{"items": ["ListingItem"], "page": 1, "page_size": 24, "total": 1}
```

#### `GET /properties/{id}`

Public detail. Accepts id or slug.

- **Access:** Public
- **Success:** 200, PropertyDetail
- **Rules:** 404 if it was never public, 410 if it was. A sold listing stays for 30 days. View counting starts in Phase 6
- **Specific errors:** 404; 410 no_longer_available

```json
// response
{"...": "rest of PropertyDetail", "description": "...", "is_negotiable": true, "lease_years_remaining": null}
```

#### `GET /properties/{id}/similar`

Similar published listings. Accepts the id only.

- **Access:** Public
- **Success:** 200, List of PropertyCard
- **Rules:** Up to 4. Same kind and district, price within 30%

```json
// response
["PropertyCard"]
```

#### `GET /sitemap`

What the website lists for search engines.

- **Access:** Public
- **Success:** 200, {properties, places}
- **Rules:** Published and under-offer properties, and places with at least 3 published listings

```json
// response
{"properties": [{"slug": "25-decimals-kira-000123", "changed_at": "2027-03-01T08:30:00Z"}], "places": ["kira-town"]}
```

#### `GET /properties/{id}/private`

Full record for editing or review.

- **Access:** Seller member with access to the listing, or staff
- **Success:** 200, PropertyPrivate
- **Specific errors:** 404

```json
// response
{"...": "rest of PropertyPrivate", "title_reference": "stored encrypted", "no_title_reason": null, "encumbrance_details": null}
```

#### `POST /properties`

Create a draft.

- **Access:** Seller member
- **Body:** seller_id, category_code, title?
- **Success:** 201, PropertyPrivate
- **Specific errors:** 403

```json
// request
{"seller_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "category_code": "residential_land", "title": "25 decimals in Kira"}
// response
{"...": "rest of PropertyPrivate", "title_reference": "stored encrypted", "no_title_reason": null, "encumbrance_details": null}
```

#### `PATCH /properties/{id}`

Change a listing.

- **Access:** Seller member with access to the listing
- **Body:** title?, description?, category_code?, price?, currency?, is_negotiable?, tenure?, lease_years_remaining?, land_size?, land_size_unit?, bedrooms?, bathrooms?, floor_area_sqm?, year_built?, condition?, has_title?, no_title_reason?, title_reference?, has_encumbrances?, encumbrance_details?, has_occupants?, occupant_details?, location?, amenities?, features?, confirm_material_change?
- **Success:** 200, PropertyPrivate
- **Rules:** Not while submitted. land_size and land_size_unit are sent together, and the size is stored in square metres. location holds district, place?, address?, latitude?, longitude?, show_exact. A material change on a listing that was approved before (published, paused, under offer or expired) needs confirm_material_change: true and returns it to review
- **Specific errors:** 409 not_editable; 409 material_change_confirmation_required

```json
// request
{"price": "175000000", "confirm_material_change": false}
// response
{"...": "rest of PropertyPrivate", "title_reference": "stored encrypted", "no_title_reason": null, "encumbrance_details": null}
```

#### `DELETE /properties/{id}`

Delete a draft.

- **Access:** Seller member with access to the listing
- **Success:** 204, no body
- **Rules:** Drafts only. Use the status endpoint to withdraw others
- **Specific errors:** 409 not_a_draft

#### `POST /properties/{id}/submit`

Send for review.

- **Access:** Seller member with access to the listing
- **Body:** declaration_accepted
- **Success:** 200, PropertyPrivate
- **Rules:** Email and phone verified. All required items present
- **Specific errors:** 422 listing_incomplete, with missing items

```json
// request
{"declaration_accepted": true}
// response
{"...": "rest of PropertyPrivate", "title_reference": "stored encrypted", "no_title_reason": null, "encumbrance_details": null}
```

#### `PATCH /properties/{id}/status`

Pause, resume, under offer, sold, withdraw, renew.

- **Access:** Seller member with access to the listing, or staff
- **Body:** status, reason?
- **Success:** 200, PropertyPrivate
- **Rules:** Allowed changes are in Workflow Design section 2. Reason required to withdraw, and for any staff change
- **Specific errors:** 409 invalid_transition; 403 staff_hold

```json
// request
{"status": "withdrawn", "reason": "Sold elsewhere"}
// response
{"...": "rest of PropertyPrivate", "title_reference": "stored encrypted", "no_title_reason": null, "encumbrance_details": null}
```

#### `POST /properties/{id}/images`

Attach an uploaded photograph.

- **Access:** Seller member with access to the listing
- **Body:** upload_key, alt_text?
- **Success:** 201, Image
- **Rules:** JPEG, PNG or WebP, up to 15 MB, at least 1200 pixels wide. At most 30
- **Specific errors:** 409 image_limit; 422 invalid_file

```json
// request
{"upload_key": "...", "alt_text": "Front view"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "url_400": "...", "url_800": "...", "url_1600": "...", "...": "rest of Image"}
```

#### `PATCH /properties/{id}/images`

Order photographs, set cover and text.

- **Access:** Seller member with access to the listing
- **Body:** images: [{id, sort_order, alt_text, is_cover}]
- **Success:** 200, List of Image
- **Rules:** Exactly one cover

```json
// request
{"images": [{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "sort_order": 0, "alt_text": "Front view", "is_cover": true}]}
// response
["Image"]
```

#### `DELETE /properties/{id}/images/{image_id}`

Remove a photograph.

- **Access:** Seller member with access to the listing
- **Success:** 204, no body
- **Rules:** A published listing keeps at least 5
- **Specific errors:** 409 image_minimum

#### `POST /properties/{id}/documents`

Attach a private document.

- **Access:** Seller member with access to the listing
- **Body:** upload_key, document_type, filename
- **Success:** 201, Document
- **Rules:** PDF, JPEG or PNG, up to 15 MB
- **Specific errors:** 409 document_limit; 422 invalid_file

```json
// request
{"upload_key": "...", "document_type": "certificate_of_title", "filename": "title.pdf"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "document_type": "certificate_of_title", "original_filename": "title.pdf", "content_type": "application/pdf", "...": "rest of Document"}
```

#### `DELETE /properties/{id}/documents/{document_id}`

Remove a document.

- **Access:** Seller member with access to the listing
- **Success:** 204, no body
- **Rules:** Refused once a check relies on it
- **Specific errors:** 409 document_in_use

#### `POST /properties/{id}/report`

Report a suspicious listing.

- **Access:** Public
- **Body:** reason, details?, email?
- **Success:** 202, no body
- **Rules:** At most 5 a day per address
- **Specific errors:** 429

```json
// request
{"reason": "fraud", "details": "The owner says it is not for sale"}
```

### 7.7 Buyer tools

#### `GET /favourites`

Saved properties.

- **Access:** Signed in
- **Success:** 200, Page of PropertyCard

```json
// response
{"items": ["PropertyCard"], "page": 1, "page_size": 24, "total": 1}
```

#### `PUT /favourites/{property_id}`

Save a property.

- **Access:** Signed in
- **Success:** 204, no body
- **Rules:** Repeating it is harmless
- **Specific errors:** 404

#### `DELETE /favourites/{property_id}`

Remove a saved property.

- **Access:** Signed in
- **Success:** 204, no body

#### `GET /saved-searches`

Saved searches.

- **Access:** Signed in
- **Success:** 200, List of SavedSearch

```json
// response
["SavedSearch"]
```

#### `POST /saved-searches`

Save a search.

- **Access:** Signed in
- **Body:** name, filters, alert_frequency?
- **Success:** 201, SavedSearch
- **Rules:** At most 20. Filters follow section 3
- **Specific errors:** 409 limit_reached

```json
// request
{"name": "Land in Kira", "filters": {"kind": "land", "location": "kira-town"}, "alert_frequency": "none"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "name": "Land in Kira", "filters": {"kind": "land", "location": "kira-town", "price_max": "200000000"}, "alert_frequency": "none", "...": "rest of SavedSearch"}
```

#### `PATCH /saved-searches/{id}`

Rename or change alerts.

- **Access:** Signed in
- **Body:** name?, alert_frequency?
- **Success:** 200, SavedSearch
- **Specific errors:** 404

```json
// request
{"alert_frequency": "weekly"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "name": "Land in Kira", "filters": {"kind": "land", "location": "kira-town", "price_max": "200000000"}, "alert_frequency": "none", "...": "rest of SavedSearch"}
```

#### `DELETE /saved-searches/{id}`

Delete a saved search.

- **Access:** Signed in
- **Success:** 204, no body
- **Specific errors:** 404

### 7.8 Enquiries

#### `POST /enquiries`

Send an enquiry.

- **Access:** Public
- **Body:** property_id, name, email, phone?, country_code?, message, accept_privacy_version, website?
- **Success:** 201, {reference, id, whatsapp_url}
- **Rules:** Message 10 to 3,000 characters. website is a hidden trap field and must be empty. 5 an hour per address. The same buyer and listing within 24 hours returns the first reference
- **Specific errors:** 409 listing_unavailable; 429

```json
// request
{"property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "name": "Amina K", "email": "amina@example.com", "phone": "+447700900000", "country_code": "GB", "message": "Is this still available?", "accept_privacy_version": "2027-01"}
// response
{"reference": "KW-ENQ-000123", "id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "whatsapp_url": "https://wa.me/..."}
```

#### `GET /enquiries`

List enquiries I may see.

- **Access:** Signed in
- **Query:** as=buyer, seller or staff; status?, property_id?, follow_up_due?
- **Success:** 200, Page of Enquiry
- **Rules:** as=staff needs reviewer or admin

```json
// response
{"items": ["Enquiry"], "page": 1, "page_size": 24, "total": 1}
```

#### `GET /enquiries/{id}`

One enquiry.

- **Access:** The buyer, members of the seller with access, reviewer, admin
- **Success:** 200, Enquiry
- **Specific errors:** 404

```json
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "reference": "KW-ENQ-000123", "property": {"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "title": "25 decimals in Kira", "slug": "25-decimals-kira-000123"}, "message": "Is this still available?", "...": "rest of Enquiry"}
```

#### `PATCH /enquiries/{id}/status`

Move an enquiry on.

- **Access:** Seller: negotiating, lost. Staff: all
- **Body:** status, reason?
- **Success:** 200, Enquiry
- **Rules:** introduced is staff only and sets introduced_at. Reason required for lost
- **Specific errors:** 409 invalid_transition

```json
// request
{"status": "introduced"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "reference": "KW-ENQ-000123", "property": {"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "title": "25 decimals in Kira", "slug": "25-decimals-kira-000123"}, "message": "Is this still available?", "...": "rest of Enquiry"}
```

#### `POST /enquiries/{id}/viewings`

Ask for a viewing.

- **Access:** The buyer, or staff
- **Body:** viewing_type, proposed_times
- **Success:** 201, Viewing
- **Rules:** 1 to 3 future times
- **Specific errors:** 422

```json
// request
{"viewing_type": "video", "proposed_times": ["2027-03-05T07:00:00Z"]}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "viewing_type": "video", "proposed_times": ["2027-03-05T07:00:00Z"], "confirmed_time": null, "...": "rest of Viewing"}
```

#### `PATCH /viewings/{id}`

Confirm, complete or cancel a viewing.

- **Access:** Staff. The buyer may cancel
- **Body:** status, confirmed_time?, outcome_notes?
- **Success:** 200, Viewing
- **Rules:** confirmed needs confirmed_time and an introduced enquiry
- **Specific errors:** 409 invalid_transition

```json
// request
{"status": "confirmed", "confirmed_time": "2027-03-05T07:00:00Z"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "viewing_type": "video", "proposed_times": ["2027-03-05T07:00:00Z"], "confirmed_time": null, "...": "rest of Viewing"}
```

### 7.9 Verification

#### `POST /verification/submit`

Ask for a check.

- **Access:** Seller: seller check. Staff: any
- **Body:** subject (seller or property), seller_id?, property_id?, check_type?
- **Success:** 201, SellerCheck or Check
- **Rules:** One open check of each type
- **Specific errors:** 409 check_already_open

```json
// request
{"subject": "property", "property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "check_type": "document_review"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "status": "in_review", "...": "rest of SellerCheck or Check"}
```

#### `GET /verification`

Queue of checks.

- **Access:** Staff all. Partner assigned. Seller own (limited fields)
- **Query:** subject?, check_type?, status?
- **Success:** 200, Page of SellerCheck or Check

```json
// response
{"items": ["SellerCheck or Check"], "page": 1, "page_size": 24, "total": 1}
```

#### `GET /verification/{id}`

One check.

- **Access:** Staff, assigned partner, seller (limited)
- **Success:** 200, SellerCheck or Check
- **Specific errors:** 404

```json
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "status": "in_review", "...": "rest of SellerCheck or Check"}
```

#### `PATCH /verification/{id}/assign`

Assign to a reviewer or partner.

- **Access:** Reviewer, admin
- **Body:** assigned_to, partner_id?
- **Success:** 200, Check
- **Rules:** Partner must be active
- **Specific errors:** 409 partner_inactive

```json
// request
{"assigned_to": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "partner_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "check_type": "document_review", "status": "in_review", "...": "rest of Check"}
```

#### `PATCH /verification/{id}/checklist`

Record checklist results.

- **Access:** Reviewer, admin, assigned partner
- **Body:** items: [{id, outcome, notes}]
- **Success:** 200, SellerCheck or Check
- **Rules:** Notes required for concern and fail

```json
// request
{"items": [{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "outcome": "ok", "notes": null}]}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "status": "in_review", "...": "rest of SellerCheck or Check"}
```

#### `POST /verification/{id}/evidence`

Add evidence.

- **Access:** Reviewer, admin, assigned partner
- **Body:** upload_key or document_id, description
- **Success:** 201, {id, description}
- **Specific errors:** 422

```json
// request
{"upload_key": "...", "description": "Registry search dated 1 March 2027"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "description": "Registry search dated 1 March 2027"}
```

#### `PUT /verification/{id}/inspection`

Record site visit.

- **Access:** Reviewer, admin, assigned partner
- **Body:** inspected_on, inspector_name, inspector_registration?, measured_latitude?, measured_longitude?, location_matches, occupants_observed, boundary_marks_seen?, access_notes?, condition_notes?, neighbours_consulted
- **Success:** 200, Check
- **Rules:** Inspection checks only
- **Specific errors:** 409 wrong_check_type

```json
// request
{"inspected_on": "2027-03-01", "inspector_name": "(name)", "location_matches": true, "occupants_observed": false, "neighbours_consulted": true}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "check_type": "document_review", "status": "in_review", "...": "rest of Check"}
```

#### `PATCH /verification/{id}/review`

Decide a check.

- **Access:** Reviewer, admin. Partner: submit findings only
- **Body:** decision, scope_checked?, public_summary?, result_notes?, limitations?, registry_search_date?, has_open_red_flag?, reason?
- **Success:** 200, SellerCheck or Check
- **Rules:** decision: submit_findings, request_info, pass, fail or revoke. Pass needs mandatory items complete, scope, limitations and no red flag, plus public_summary for property checks and the search date for document reviews. valid_until is calculated
- **Specific errors:** 409 checks_incomplete; 409 approver_not_independent; 409 red_flag_open

```json
// request
{"decision": "pass", "scope_checked": "Title and registry search", "public_summary": "Documents matched the registry search", "limitations": "Not a guarantee of ownership", "registry_search_date": "2027-03-01"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "status": "in_review", "...": "rest of SellerCheck or Check"}
```

#### `GET /partners`

List partners.

- **Access:** Reviewer, admin
- **Query:** profession?, is_active?
- **Success:** 200, List of Partner

```json
// response
["Partner"]
```

#### `POST /partners`

Register a partner.

- **Access:** Admin
- **Body:** name, profession, registration_body?, registration_number?
- **Success:** 201, Partner
- **Rules:** Starts inactive

```json
// request
{"name": "(partner name)", "profession": "surveyor"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "name": "(partner name)", "profession": "surveyor", "registration_body": null, "...": "rest of Partner"}
```

#### `PATCH /partners/{id}`

Change or activate a partner.

- **Access:** Admin
- **Body:** is_active?, name?, registration_number?, member_emails?
- **Success:** 200, Partner
- **Rules:** Activation needs a registration number
- **Specific errors:** 409 registration_required

```json
// request
{"is_active": true}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "name": "(partner name)", "profession": "surveyor", "registration_body": null, "...": "rest of Partner"}
```

### 7.10 Featured listings

#### `POST /featured-listings`

Request or create a promotion.

- **Access:** Seller member with access to the listing, or finance
- **Body:** property_id, starts_at, days, agreed_price?
- **Success:** 201, Featured
- **Rules:** Listing must be published. Only finance sets the price
- **Specific errors:** 409 listing_not_published

```json
// request
{"property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "starts_at": "2027-03-01T08:30:00Z", "days": 30}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "starts_at": "2027-03-01T08:30:00Z", "ends_at": "2027-03-31T08:30:00Z", "...": "rest of Featured"}
```

#### `GET /featured-listings`

List promotions.

- **Access:** Seller own. Finance all
- **Query:** status?, property_id?
- **Success:** 200, Page of Featured

```json
// response
{"items": ["Featured"], "page": 1, "page_size": 24, "total": 1}
```

#### `PATCH /featured-listings/{id}`

Set terms, activate or end.

- **Access:** Finance, admin
- **Body:** agreed_price?, starts_at?, ends_at?, status?, payment_waiver_reason?
- **Success:** 200, Featured
- **Rules:** Active needs confirmed payment covering the price, or a waiver
- **Specific errors:** 409 payment_required; 409 no_free_slot

```json
// request
{"status": "active"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "starts_at": "2027-03-01T08:30:00Z", "ends_at": "2027-03-31T08:30:00Z", "...": "rest of Featured"}
```

#### `POST /featured-listings/{id}/payment`

Record a payment.

- **Access:** Finance, admin
- **Body:** amount, currency, method, provider_reference?, paid_at, evidence_upload_key?
- **Success:** 201, Payment
- **Rules:** Created as pending
- **Specific errors:** 409 duplicate_reference

```json
// request
{"amount": "150000", "currency": "UGX", "method": "mobile_money", "provider_reference": "ABC123", "paid_at": "2027-03-01T08:30:00Z"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_record_id": null, "featured_listing_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "invoice_id": null, "...": "rest of Payment"}
```

### 7.11 Agreements, transactions and commissions

#### `POST /commission-agreements`

Record an agreement.

- **Access:** Finance, admin
- **Body:** seller_id, property_id?, commission_type, percentage?, fixed_amount?, minimum_amount?, currency, due_event, introduction_months, tax_inclusive, starts_on, ends_on?
- **Success:** 201, Agreement
- **Rules:** Amounts must fit the type. Starts as draft
- **Specific errors:** 422

```json
// request
{"seller_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_type": "percentage", "percentage": "3.000", "currency": "UGX", "due_event": "sale_agreement_signed", "introduction_months": 12, "tax_inclusive": false, "starts_on": "2027-02-20"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "seller_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": null, "commission_type": "percentage", "...": "rest of Agreement"}
```

#### `GET /commission-agreements`

List agreements.

- **Access:** Seller own. Finance all
- **Query:** seller_id?, status?
- **Success:** 200, Page of Agreement

```json
// response
{"items": ["Agreement"], "page": 1, "page_size": 24, "total": 1}
```

#### `PATCH /commission-agreements/{id}`

Activate, end or cancel.

- **Access:** Finance, admin
- **Body:** status, signed_on?, signed_upload_key?, ends_on?
- **Success:** 200, Agreement
- **Rules:** Active needs the signed file and date. Terms cannot change once active. End it and create another
- **Specific errors:** 409 agreement_locked

```json
// request
{"status": "active", "signed_on": "2027-02-20", "signed_upload_key": "..."}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "seller_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": null, "commission_type": "percentage", "...": "rest of Agreement"}
```

#### `POST /transactions`

Open a transaction.

- **Access:** Finance, admin
- **Body:** property_id, enquiry_id?, commission_agreement_id?, expected_price
- **Success:** 201, {transaction, commission}
- **Rules:** Uses the agreement in force on the introduction date. One live transaction per property
- **Specific errors:** 409 transaction_exists; 409 no_agreement

```json
// request
{"property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "enquiry_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "expected_price": "350000000"}
// response
{"transaction": "Transaction", "commission": "Commission"}
```

#### `GET /transactions`

List transactions.

- **Access:** Seller own. Finance all
- **Query:** status?, seller_id?, from?, to?
- **Success:** 200, Page of Transaction

```json
// response
{"items": ["Transaction"], "page": 1, "page_size": 24, "total": 1}
```

#### `PATCH /transactions/{id}`

Record progress.

- **Access:** Finance, admin
- **Body:** status, sale_price?, agreement_signed_on?, completed_on?, outcome_notes?
- **Success:** 200, {transaction, commission}
- **Rules:** Completed needs price and date, marks the listing sold and the enquiry won, and sets commission due if not already due
- **Specific errors:** 409 invalid_transition

```json
// request
{"status": "completed", "sale_price": "350000000", "completed_on": "2027-05-10"}
// response
{"transaction": "Transaction", "commission": "Commission"}
```

#### `GET /commissions`

List commissions.

- **Access:** Seller own. Finance all
- **Query:** status?, overdue?, from?, to?
- **Success:** 200, Page of Commission

```json
// response
{"items": ["Commission"], "page": 1, "page_size": 24, "total": 1}
```

#### `PATCH /commissions/{id}`

Dispute, waive or set the due date.

- **Access:** Finance, admin. Waive: admin only
- **Body:** status?, due_on?, notes?
- **Success:** 200, Commission
- **Rules:** Amounts are never typed in. Notes required for disputed and waived. paid and part_paid are set by payments
- **Specific errors:** 409 invalid_transition

```json
// request
{"status": "disputed", "notes": "Seller questions the price"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "transaction_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_agreement_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "terms_snapshot": {"type": "percentage", "percentage": "3.000"}, "...": "rest of Commission"}
```

#### `POST /commissions/{id}/payments`

Record a commission payment.

- **Access:** Finance, admin
- **Body:** amount, currency, method, provider_reference?, paid_at, invoice_id?, evidence_upload_key?
- **Success:** 201, Payment
- **Rules:** Cannot exceed the balance
- **Specific errors:** 409 exceeds_balance

```json
// request
{"amount": "4000000", "currency": "UGX", "method": "bank_transfer", "paid_at": "2027-03-01T08:30:00Z"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_record_id": null, "featured_listing_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "invoice_id": null, "...": "rest of Payment"}
```

#### `PATCH /payments/{id}`

Confirm, fail or refund a payment.

- **Access:** Finance, admin
- **Body:** status, reason?
- **Success:** 200, Payment
- **Rules:** Confirming updates the promotion or commission. Audited
- **Specific errors:** 409 invalid_transition

```json
// request
{"status": "confirmed"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_record_id": null, "featured_listing_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "invoice_id": null, "...": "rest of Payment"}
```

#### `GET /payments`

Payment history.

- **Access:** Seller own. Finance all
- **Query:** status?, seller_id?, from?, to?
- **Success:** 200, Page of Payment

```json
// response
{"items": ["Payment"], "page": 1, "page_size": 24, "total": 1}
```

#### `POST /invoices`

Record an invoice.

- **Access:** Finance, admin
- **Body:** commission_record_id or featured_listing_id, subtotal, tax_rate, due_on, fiscal_reference?
- **Success:** 201, Invoice
- **Rules:** Tax and total are calculated. The number is assigned
- **Specific errors:** 422

```json
// request
{"commission_record_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "subtotal": "10500000", "tax_rate": "0", "due_on": "2027-04-16"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "invoice_number": "KW-INV-2027-0001", "seller_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_record_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "...": "rest of Invoice"}
```

#### `GET /invoices`

List invoices.

- **Access:** Seller own. Finance all
- **Query:** status?, seller_id?
- **Success:** 200, Page of Invoice

```json
// response
{"items": ["Invoice"], "page": 1, "page_size": 24, "total": 1}
```

#### `PATCH /invoices/{id}`

Issue or void.

- **Access:** Finance, admin
- **Body:** status, fiscal_reference?
- **Success:** 200, Invoice
- **Rules:** An issued invoice cannot be edited, only voided
- **Specific errors:** 409 invoice_locked

```json
// request
{"status": "issued"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "invoice_number": "KW-INV-2027-0001", "seller_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "commission_record_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "...": "rest of Invoice"}
```

### 7.12 Administration

#### `GET /admin/dashboard`

Queues and key figures.

- **Access:** Any staff, limited to their area
- **Success:** 200, Dashboard

```json
// response
{"queues": {"seller_checks": 3, "listings_submitted": 5, "property_checks": 4, "reports_open": 1, "follow_ups_due": 6, "featured_requests": 2}, "totals": {"properties": 80, "active_listings": 52, "verified_listings": 40, "sellers": 18, "buyers": 310, "enquiries": 95, "viewings": 14, "completed_transactions": 2}, "money": {"commission_due": "21000000", "commission_collected": "10500000", "featured_revenue": "600000", "currency": "UGX"}, "conversion": {"enquiry_to_viewing": "0.147", "viewing_to_sale": "0.143"}, "...": "rest of Dashboard"}
```

#### `GET /admin/users`

Find users.

- **Access:** Admin
- **Query:** q?, role?, status?
- **Success:** 200, Page of User

```json
// response
{"items": ["User"], "page": 1, "page_size": 24, "total": 1}
```

#### `PATCH /admin/users/{id}`

Change roles, suspend or reinstate.

- **Access:** Admin
- **Body:** roles?, status?, reason
- **Success:** 200, User
- **Rules:** Suspending ends sessions and hides listings of sellers they solely own. The last admin cannot be removed
- **Specific errors:** 409 last_admin

```json
// request
{"status": "suspended", "reason": "Upheld fraud report"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "email": "amina@example.com", "full_name": "Amina K", "phone": "+256700000000", "...": "rest of User"}
```

#### `PATCH /admin/sellers/{id}/status`

Suspend, close or reinstate a seller.

- **Access:** Admin
- **Body:** status, reason
- **Success:** 200, SellerPrivate
- **Rules:** Suspension hides the seller's listings

```json
// request
{"status": "suspended", "reason": "Upheld fraud report"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "slug": "sample-agency", "display_name": "Sample Agency", "category": "agency", "...": "rest of SellerPrivate"}
```

#### `GET /admin/properties/pending`

Listings waiting for review.

- **Access:** Reviewer, admin
- **Success:** 200, Page of PropertyPrivate
- **Rules:** Oldest first

```json
// response
{"items": ["PropertyPrivate"], "page": 1, "page_size": 24, "total": 1}
```

#### `GET /admin/properties`

All listings, any status.

- **Access:** Reviewer, admin
- **Query:** q?, status?, seller_id?
- **Success:** 200, Page of PropertyCard

```json
// response
{"items": ["PropertyCard"], "page": 1, "page_size": 24, "total": 1}
```

#### `PATCH /admin/properties/{id}/approve`

Publish.

- **Access:** Reviewer, admin
- **Body:** commission_waiver_reason?
- **Success:** 200, PropertyPrivate
- **Rules:** Current seller check, and an active agreement. Only admin may waive the agreement
- **Specific errors:** 409 seller_not_verified; 409 agreement_required

```json
// request
{}
// response
{"...": "rest of PropertyPrivate", "title_reference": "stored encrypted", "no_title_reason": null, "encumbrance_details": null}
```

#### `PATCH /admin/properties/{id}/reject`

Reject or request changes.

- **Access:** Reviewer, admin
- **Body:** outcome, reason
- **Success:** 200, PropertyPrivate
- **Rules:** outcome: rejected or changes_requested. Reason 10 to 1,000 characters
- **Specific errors:** 409 invalid_transition

```json
// request
{"outcome": "changes_requested", "reason": "Please add a photograph of the access road"}
// response
{"...": "rest of PropertyPrivate", "title_reference": "stored encrypted", "no_title_reason": null, "encumbrance_details": null}
```

#### `GET /admin/reports`

Management report.

- **Access:** Finance, admin
- **Query:** report, from, to, format?
- **Success:** 200, {columns, rows} or CSV
- **Rules:** report: listings, verification, enquiries, conversion, commissions or featured. At most 366 days

```json
// response
{"columns": ["month", "enquiries"], "rows": [["2027-03", 42]]}
```

#### `GET /admin/listing-reports`

Public reports of listings.

- **Access:** Reviewer, admin
- **Query:** status?
- **Success:** 200, Page of ListingReport
- **Rules:** Fraud first

```json
// response
{"items": ["ListingReport"], "page": 1, "page_size": 24, "total": 1}
```

#### `PATCH /admin/listing-reports/{id}`

Handle a report.

- **Access:** Reviewer, admin
- **Body:** status, resolution?
- **Success:** 200, ListingReport
- **Rules:** Resolution required to close

```json
// request
{"status": "upheld", "resolution": "Owner confirmed not for sale"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "property_id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "reason": "fraud", "details": "...", "...": "rest of ListingReport"}
```

#### `GET /admin/support-requests`

Support queue.

- **Access:** Reviewer, admin
- **Query:** status?, topic?
- **Success:** 200, Page of Support

```json
// response
{"items": ["Support"], "page": 1, "page_size": 24, "total": 1}
```

#### `PATCH /admin/support-requests/{id}`

Assign or close.

- **Access:** Reviewer, admin
- **Body:** status?, assigned_to?
- **Success:** 200, Support
- **Rules:** Data requests: admin only

```json
// request
{"status": "closed"}
// response
{"id": "8f14e45f-ceea-4e7a-9c1b-2f0d3a6b7c10", "topic": "general", "name": "Amina K", "email": "amina@example.com", "...": "rest of Support"}
```

#### `GET /admin/audit-logs`

Read the audit log.

- **Access:** Admin
- **Query:** actor?, entity_type?, entity_id?, action?, from?, to?
- **Success:** 200, Page of AuditEntry
- **Rules:** Read only. No endpoint changes it

```json
// response
{"items": ["AuditEntry"], "page": 1, "page_size": 24, "total": 1}
```

#### `GET /admin/settings`

Read settings.

- **Access:** Admin
- **Success:** 200, List of settings

```json
// response
[{"key": "listing_valid_days", "value": 90, "description": "Days before a listing must be reconfirmed"}]
```

#### `PATCH /admin/settings/{key}`

Change a setting.

- **Access:** Admin
- **Body:** value, reason
- **Success:** 200, {key, value}
- **Rules:** Checked against the setting's type. Audited
- **Specific errors:** 422

```json
// request
{"value": 60, "reason": "Shorter renewal"}
// response
{"key": "listing_valid_days", "value": 60}
```

### 7.13 Support and health

#### `POST /support-requests`

Contact form.

- **Access:** Public
- **Body:** name, email, topic, message, website?
- **Success:** 202, no body
- **Rules:** 5 an hour per address. Same trap field as enquiries
- **Specific errors:** 429

```json
// request
{"name": "Amina K", "email": "amina@example.com", "topic": "general", "message": "Do you cover Jinja?"}
```

#### `GET /health`

Is the process alive?.

- **Access:** Public
- **Success:** 200, {status}

```json
// response
{"status": "ok"}
```

#### `GET /health/ready`

Can it reach the database?.

- **Access:** Internal network only
- **Success:** 200, {status, database}
- **Specific errors:** 503 database_unavailable
- **Rules:** The website does not forward this address

```json
// response
{"status": "ok", "database": "ok"}
```

## 8. Role checks that must be tested

| Attempt | Expected |
|---|---|
| Buyer creates a property | 403 |
| Seller opens `/admin/dashboard` | 403 |
| Seller reads another seller's enquiry | 404 |
| Agent edits a colleague's unassigned listing | 404 |
| Partner opens a document from an unassigned check | 404 |
| Reviewer confirms a payment | 403 |
| Finance publishes a listing | 403 |
| Approver of KWELI Verified performed one of the checks | 409 |
| Suspended user with an old cookie | 401 |
| Staff without multi-factor login | 403 `mfa_required` |

## 9. Additions to the endpoints in the brief

Every endpoint in the brief is present. Additions cover needs the brief describes without an endpoint: email, phone and multi-factor checks, uploads and protected downloads, submission and status changes, viewings, saved items, agreements, invoices, partners, listing reports, support, audit log and settings.
