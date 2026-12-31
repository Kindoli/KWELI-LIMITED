# KWELI Database Design

Derived from the [PRD](../business/04_KWELI_PRD.md). Target: PostgreSQL 16 or later.

**Tested.** The scripts below were run in order on PostgreSQL 16. The tables, seed data and sample data loaded without error, and these rules were exercised: badge logic, second-person approval, badge removal on revocation, append-only audit log, status history, listing completeness, commission terms and part-payment balance.

| Script | Contents |
|---|---|
| [01_schema.sql](sql/01_schema.sql) | 49 tables, keys and rules |
| [02_indexes_triggers_views.sql](sql/02_indexes_triggers_views.sql) | Indexes, triggers, badge logic, reporting views |
| [03_seed_uganda.sql](sql/03_seed_uganda.sql) | Uganda, 136 districts, launch-area places, categories, amenities, settings, checklists |
| [04_sample_data.sql](sql/04_sample_data.sql) | Invented records for development only |

**Since Phase 4** there are two more columns: `users.wants_to_sell` (the choice at registration) and `properties.reviewed_price` (the last approved price, so a rise of more than 10% is noticed even in small steps).

**Since Phase 2 these scripts are history.** The live versions are in `backend/migrations/` and `backend/app/seeds/`, and a migration is the only way the database changes. Tests repeat the checks above on PostgreSQL 17.

## 1. Design decisions

| Decision | Reason |
|---|---|
| UUID keys for anything seen outside, small integers for places | UUIDs cannot be guessed or counted. Places are public |
| `NUMERIC(18,2)` for money, never floating point | Exact arithmetic. `currencies.minor_units` controls display, and UGX shows no decimals |
| `timestamptz` everywhere | PostgreSQL stores UTC. The website displays local time |
| Text with a `CHECK` instead of `ENUM` types | A new status is a small, reversible migration |
| Seller checks and property checks in different tables | C14: one must never be mistaken for the other |
| Badges calculated by a view, not stored | An expired or revoked check disappears immediately, with no job to fail |
| KWELI Verified guarded by a trigger | The most important brand rule holds even if application code has a bug |
| Featured has no link to verification | Money never buys a badge |
| Commission terms copied into each commission record | Later changes to an agreement do not rewrite history |
| Title references encrypted by the application | A stolen database copy does not reveal them |
| `notifications` doubles as a queue | No message broker to pay for or operate |
| Exact and public coordinates stored separately | The API reads only the public pair, so exact positions cannot leak by mistake |

**Rule placement.** The database enforces rules that must never be broken. Rules that may change, such as requiring a commission agreement (C18), live in the application and read `platform_settings`.

## 2. Entity relationship diagram

One diagram for 49 tables would be unreadable, so it is split by module. Links to `users` that only record who did something are omitted.

**Core view**

```mermaid
erDiagram
  users ||--o{ seller_members : "acts for"
  seller_profiles ||--o{ seller_members : has
  seller_profiles ||--o{ seller_verification_records : "checked by"
  seller_profiles ||--o{ properties : lists
  properties ||--|| property_locations : at
  properties ||--o{ property_images : shows
  properties ||--o{ property_documents : "supported by"
  properties ||--o{ verification_records : "checked by"
  properties ||--o{ enquiries : receives
  properties ||--o{ featured_listings : "promoted by"
  enquiries ||--o{ viewing_requests : "leads to"
  enquiries |o--o{ transactions : "leads to"
  seller_profiles ||--o{ commission_agreements : signs
  commission_agreements |o--o{ transactions : "applies to"
  transactions ||--o| commission_records : earns
  commission_records |o--o{ payment_records : "settled by"
  featured_listings |o--o{ payment_records : "settled by"
```

**Geography**

```mermaid
erDiagram
  districts ||--o{ cities : district_id
  currencies ||--o{ countries : default_currency
  regions ||--o{ districts : region_id
  cities |o--o{ locations : city_id
  districts ||--o{ locations : district_id
  countries ||--o{ regions : country_code
```

**Users and sellers**

```mermaid
erDiagram
  users |o--o{ consent_records : user_id
  seller_profiles ||--o{ seller_documents : seller_id
  seller_profiles ||--o{ seller_members : seller_id
  users ||--o{ seller_members : user_id
  countries ||--o{ seller_profiles : country_code
  seller_profiles ||--o{ seller_verification_records : seller_id
  users ||--o{ user_roles : user_id
  users ||--o{ user_sessions : user_id
  users ||--o{ user_tokens : user_id
```

**Properties**

```mermaid
erDiagram
  property_categories ||--o{ properties : category_code
  currencies ||--o{ properties : currency
  seller_profiles ||--o{ properties : seller_id
  amenities ||--o{ property_amenities : amenity_code
  properties ||--o{ property_amenities : property_id
  property_categories |o--o{ property_categories : parent_code
  properties ||--o{ property_documents : property_id
  properties ||--o{ property_features : property_id
  properties ||--o{ property_images : property_id
  districts ||--o{ property_locations : district_id
  locations |o--o{ property_locations : location_id
  properties ||--o| property_locations : property_id
  properties ||--o{ property_status_history : property_id
  properties {
    uuid id PK
    text reference UK
    uuid seller_id FK
    text status
    numeric price
    text tenure
  }
```

**Marketplace**

```mermaid
erDiagram
  users |o--o{ enquiries : buyer_user_id
  properties ||--o{ enquiries : property_id
  seller_profiles ||--o{ enquiries : seller_id
  enquiries ||--o{ enquiry_status_history : enquiry_id
  properties ||--o{ favourites : property_id
  users ||--o{ favourites : user_id
  properties ||--o{ property_view_daily : property_id
  properties ||--o{ property_views : property_id
  users ||--o{ saved_searches : user_id
  enquiries ||--o{ viewing_requests : enquiry_id
```

**Verification**

```mermaid
erDiagram
  verification_records ||--o| inspection_records : verification_id
  partner_organisations ||--o{ partner_members : partner_id
  users ||--o{ partner_members : user_id
  seller_verification_records |o--o{ verification_checklists : seller_verification_id
  verification_records |o--o{ verification_checklists : verification_id
  property_documents |o--o{ verification_documents : property_document_id
  seller_documents |o--o{ verification_documents : seller_document_id
  seller_verification_records |o--o{ verification_documents : seller_verification_id
  verification_records |o--o{ verification_documents : verification_id
  partner_organisations |o--o{ verification_records : partner_id
  properties ||--o{ verification_records : property_id
  verification_records {
    uuid id PK
    text check_type
    text status
    uuid performed_by FK
    date valid_until
  }
```

**Money**

```mermaid
erDiagram
  currencies ||--o{ commission_agreements : currency
  properties |o--o{ commission_agreements : property_id
  seller_profiles ||--o{ commission_agreements : seller_id
  commission_agreements ||--o{ commission_records : commission_agreement_id
  currencies ||--o{ commission_records : currency
  transactions ||--o| commission_records : transaction_id
  currencies ||--o{ featured_listings : currency
  properties ||--o{ featured_listings : property_id
  commission_records |o--o{ invoices : commission_record_id
  currencies ||--o{ invoices : currency
  featured_listings |o--o{ invoices : featured_listing_id
  seller_profiles ||--o{ invoices : seller_id
  commission_records |o--o{ payment_records : commission_record_id
  currencies ||--o{ payment_records : currency
  featured_listings |o--o{ payment_records : featured_listing_id
  invoices |o--o{ payment_records : invoice_id
  commission_agreements |o--o{ transactions : commission_agreement_id
  currencies ||--o{ transactions : currency
  enquiries |o--o{ transactions : enquiry_id
  properties ||--o{ transactions : property_id
  seller_profiles ||--o{ transactions : seller_id
```

**Administration**

```mermaid
erDiagram
  users |o--o{ notifications : user_id
  properties ||--o{ reports : property_id
  users |o--o{ reports : reporter_user_id
  users |o--o{ support_requests : user_id
  audit_logs {
    bigint id PK
    text action
    text entity_type
    text entity_id
  }
```


## 3. Tables

Generated from the tested database, so it matches the scripts exactly.

### Geography

#### `currencies`

Currencies and how many decimals each uses. UGX uses none.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| code | char(3) | Yes |  | PK |
| name | text | Yes |  |  |
| minor_units | smallint | Yes | `2` |  |

Rules:

- `(((minor_units >= 0) AND (minor_units <= 4)))`

#### `countries`

Markets. Only active countries appear to users.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| code | char(2) | Yes |  | PK |
| name | text | Yes |  | Unique |
| default_currency | char(3) | Yes |  | FK to currencies |
| phone_prefix | text | Yes |  |  |
| timezone | text | Yes |  |  |
| is_active | boolean | Yes | `false` |  |

#### `regions`

First administrative level, for example Central.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | integer | Yes | `identity` | PK |
| country_code | char(2) | Yes |  | FK to countries, Unique with code |
| code | text | Yes |  | Unique with country_code |
| name | text | Yes |  |  |

#### `districts`

Second administrative level: district in Uganda, county in Kenya.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | integer | Yes | `identity` | PK |
| region_id | integer | Yes |  | FK to regions, Unique with slug |
| code | text | Yes |  | Unique |
| name | text | Yes |  |  |
| slug | text | Yes |  | Unique with region_id |
| is_launch_area | boolean | Yes | `false` |  |

#### `cities`

City, municipality or town within a district.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | integer | Yes | `identity` | PK |
| district_id | integer | Yes |  | FK to districts, Unique with slug |
| name | text | Yes |  |  |
| slug | text | Yes |  | Unique with district_id |

#### `locations`

Neighbourhoods buyers search for. Each can have a landing page.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | integer | Yes | `identity` | PK |
| district_id | integer | Yes |  | FK to districts |
| city_id | integer | No |  | FK to cities |
| name | text | Yes |  |  |
| slug | text | Yes |  | Unique, because the page address holds only the slug |
| is_popular | boolean | Yes | `false` |  |
| intro_text | text | No |  |  |

### Users and sellers

#### `users`

Every person who can log in. country_code is where the person lives, so it may be any country and has no foreign key.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| email | citext | Yes |  | Unique |
| full_name | text | Yes |  |  |
| phone | text | No |  |  |
| password_hash | text | Yes |  |  |
| country_code | char(2) | No |  |  |
| email_verified_at | timestamptz | No |  |  |
| phone_verified_at | timestamptz | No |  |  |
| mfa_secret_encrypted | bytea | No |  |  |
| mfa_enabled_at | timestamptz | No |  |  |
| status | text | Yes | `'active'` |  |
| status_reason | text | No |  |  |
| last_login_at | timestamptz | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `(((length(full_name) >= 2) AND (length(full_name) <= 120)))`
- `((phone ~ '^\+[1-9][0-9]{7,14}$'))`
- `status` is one of: `active`, `suspended`, `deleted`

#### `user_roles`

Roles held by each user. A user may hold several.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| user_id | uuid | Yes |  | PK, FK to users (cascade) |
| role | text | Yes |  | PK |
| granted_by | uuid | No |  | FK to users |
| granted_at | timestamptz | Yes | `now()` |  |

Rules:

- `role` is one of: `buyer`, `seller`, `partner`, `reviewer`, `finance`, `admin`

#### `user_sessions`

Server-side sessions. Only a SHA-256 hash of the cookie token is stored.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| user_id | uuid | Yes |  | FK to users (cascade) |
| token_hash | bytea | Yes |  | Unique |
| mfa_passed | boolean | Yes | `false` |  |
| ip | inet | No |  |  |
| user_agent | text | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |
| last_seen_at | timestamptz | Yes | `now()` |  |
| expires_at | timestamptz | Yes |  |  |
| revoked_at | timestamptz | No |  |  |

Indexes: `ix_user_sessions_user btree (user_id) WHERE (revoked_at IS NULL)`

#### `user_tokens`

Single-use links and one-time codes.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| user_id | uuid | Yes |  | FK to users (cascade) |
| purpose | text | Yes |  |  |
| token_hash | bytea | Yes |  |  |
| attempts | smallint | Yes | `0` |  |
| expires_at | timestamptz | Yes |  |  |
| used_at | timestamptz | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |

Rules:

- `purpose` is one of: `verify_email`, `verify_phone`, `reset_password`

Indexes: `ix_user_tokens_lookup btree (user_id, purpose) WHERE (used_at IS NULL)`

#### `consent_records`

Evidence of what a person accepted, which version, and when.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| user_id | uuid | No |  | FK to users |
| email | citext | No |  |  |
| purpose | text | Yes |  |  |
| document_version | text | Yes |  |  |
| granted | boolean | Yes |  |  |
| recorded_at | timestamptz | Yes | `now()` |  |

Rules:

- `(((user_id IS NOT NULL) OR (email IS NOT NULL) OR (purpose = 'analytics')))`
- `purpose` is one of: `terms`, `privacy`, `marketing`, `cross_border`, `analytics`

#### `seller_profiles`

The selling party: a person or a business. Public fields are display_name, slug, category, bio and logo only.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| category | text | Yes |  |  |
| display_name | text | Yes |  |  |
| slug | text | Yes |  | Unique |
| legal_name | text | Yes |  |  |
| registration_number | text | No |  |  |
| tax_identifier | text | No |  |  |
| licence_number | text | No |  |  |
| licence_authority | text | No |  |  |
| licence_expires_on | date | No |  |  |
| country_code | char(2) | Yes |  | FK to countries |
| bio | text | No |  |  |
| logo_blob_key | text | No |  |  |
| contact_email | citext | Yes |  |  |
| contact_phone | text | Yes |  |  |
| status | text | Yes | `'active'` |  |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `category` is one of: `individual_owner`, `landowner`, `agent`, `agency`, `developer`
- `status` is one of: `active`, `suspended`, `closed`

#### `seller_members`

Who may act for a seller. Agents manage only listings assigned to them.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| seller_id | uuid | Yes |  | PK, FK to seller_profiles (cascade) |
| user_id | uuid | Yes |  | PK, FK to users (cascade) |
| permission | text | Yes |  |  |
| added_at | timestamptz | Yes | `now()` |  |

Rules:

- `permission` is one of: `owner`, `manager`, `agent`

Indexes: `ix_seller_members_user btree (user_id)`

#### `seller_documents`

Private identity and business documents. Never public.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| seller_id | uuid | Yes |  | FK to seller_profiles (cascade) |
| document_type | text | Yes |  |  |
| blob_key | text | Yes |  | Unique |
| original_filename | text | Yes |  |  |
| content_type | text | Yes |  |  |
| size_bytes | integer | Yes |  |  |
| sha256 | bytea | Yes |  |  |
| scan_status | text | Yes | `'pending'` |  |
| uploaded_by | uuid | Yes |  | FK to users |
| created_at | timestamptz | Yes | `now()` |  |
| delete_after | date | No |  |  |

Rules:

- `document_type` is one of: `national_id`, `passport`, `company_certificate`, `tax_certificate`, `licence`, `authority_letter`, `other`
- `scan_status` is one of: `pending`, `clean`, `infected`, `failed`
- `((size_bytes > 0))`

Indexes: `ix_seller_documents_seller btree (seller_id)`

#### `seller_verification_records`

Checks on the seller. Deliberately separate from property checks.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| seller_id | uuid | Yes |  | FK to seller_profiles |
| status | text | Yes | `'pending'` |  |
| submitted_by | uuid | Yes |  | FK to users |
| performed_by | uuid | No |  | FK to users |
| performed_at | timestamptz | No |  |  |
| scope_checked | text | No |  |  |
| result_notes | text | No |  |  |
| limitations | text | No |  |  |
| valid_until | date | No |  |  |
| revoked_at | timestamptz | No |  |  |
| revoked_reason | text | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `(((status <> 'passed') OR ((performed_by IS NOT NULL) AND (performed_at IS NOT NULL) AND (scope_checked IS NOT NULL) AND (limitations IS NOT NULL) AND (valid_until IS NOT NULL))))`
- `(((status <> 'revoked') OR (revoked_reason IS NOT NULL)))`
- `status` is one of: `pending`, `in_review`, `info_requested`, `passed`, `failed`, `revoked`

Indexes: `ix_seller_verif_current btree (seller_id, valid_until) WHERE (status = 'passed')`; `ix_seller_verif_queue btree (created_at) WHERE (status = ANY (ARRAY['pending', 'in_review']))`

### Properties

#### `property_categories`

Land and home categories. kind decides which fields a listing needs.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| code | text | Yes |  | PK |
| parent_code | text | No |  | FK to property_categories |
| name | text | Yes |  |  |
| kind | text | Yes |  |  |
| sort_order | smallint | Yes | `0` |  |
| is_active | boolean | Yes | `true` |  |

Rules:

- `kind` is one of: `land`, `home`

#### `properties`

Land and homes for sale. Contains no vehicle attributes.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| reference | text | Yes | `('KW-P-'\|\| lpad((nextval('property_ref_seq')), 6, '0'))` | Unique |
| slug | text | No |  | Unique |
| seller_id | uuid | Yes |  | FK to seller_profiles |
| assigned_user_id | uuid | No |  | FK to users |
| created_by | uuid | Yes |  | FK to users |
| category_code | text | Yes |  | FK to property_categories |
| status | text | Yes | `'draft'` |  |
| title | text | No |  |  |
| description | text | No |  |  |
| location_label | text | No |  |  |
| price | numeric(18,2) | No |  |  |
| currency | char(3) | Yes | `'UGX'` | FK to currencies |
| is_negotiable | boolean | Yes | `false` |  |
| tenure | text | No |  |  |
| lease_years_remaining | smallint | No |  |  |
| land_size_sqm | numeric(14,2) | No |  |  |
| land_size_unit | text | No |  |  |
| bedrooms | smallint | No |  |  |
| bathrooms | smallint | No |  |  |
| floor_area_sqm | numeric(12,2) | No |  |  |
| year_built | smallint | No |  |  |
| condition | text | No |  |  |
| is_luxury | boolean | Yes | `false` |  |
| has_title | boolean | No |  |  |
| title_reference_encrypted | bytea | No |  |  |
| no_title_reason | text | No |  |  |
| has_encumbrances | boolean | No |  |  |
| encumbrance_details | text | No |  |  |
| has_occupants | boolean | No |  |  |
| occupant_details | text | No |  |  |
| commission_waiver_reason | text | No |  |  |
| commission_waived_by | uuid | No |  | FK to users |
| staff_hold | boolean | Yes | `false` |  |
| published_at | timestamptz | No |  |  |
| expires_at | timestamptz | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |
| search_vector | tsvector | No | `generated` |  |

Rules:

- `(((status = ANY (ARRAY['draft', 'withdrawn'])) OR ((title IS NOT NULL) AND (description IS NOT NULL) AND (slug IS NOT NULL) AND (price IS NOT NULL) AND (tenure IS NOT NULL) AND (has_title IS NOT NULL) AND (has_encumbrances IS NOT NULL) AND (has_occupants IS NOT NULL))))`
- `(((status = ANY (ARRAY['draft', 'withdrawn'])) OR (tenure <> 'leasehold') OR (lease_years_remaining IS NOT NULL)))`
- `(((status = ANY (ARRAY['draft', 'withdrawn'])) OR has_title OR (no_title_reason IS NOT NULL)))`
- `(((bathrooms >= 0) AND (bathrooms <= 50)))`
- `(((bedrooms >= 0) AND (bedrooms <= 50)))`
- `(((commission_waiver_reason IS NULL) = (commission_waived_by IS NULL)))`
- `condition` is one of: `new`, `excellent`, `good`, `needs_work`, `under_construction`
- `((length(description) <= 6000))`
- `((floor_area_sqm > (0)))`
- `((land_size_sqm > (0)))`
- `land_size_unit` is one of: `acre`, `decimal`, `sqm`, `hectare`
- `(((lease_years_remaining >= 1) AND (lease_years_remaining <= 999)))`
- `((price > (0)))`
- `status` is one of: `draft`, `submitted`, `changes_requested`, `published`, `paused`, `under_offer`, `sold`, `withdrawn`, `expired`, `rejected`
- `tenure` is one of: `mailo`, `freehold`, `leasehold`, `customary`
- `((length(title) <= 120))`
- `(((year_built >= 1850) AND (year_built <= 2100)))`
- `(((status <> 'published') OR ((published_at IS NOT NULL) AND (expires_at IS NOT NULL))))`

Indexes: `ix_properties_expiry btree (expires_at) WHERE (status = 'published')`; `ix_properties_newest btree (published_at DESC, id) WHERE (status = 'published')`; `ix_properties_price btree (category_code, price) WHERE (status = 'published')`; `ix_properties_queue btree (updated_at) WHERE (status = 'submitted')`; `ix_properties_search gin (search_vector)`; `ix_properties_seller btree (seller_id, status)`; `ix_properties_title_trgm gin (title gin_trgm_ops)`

#### `property_locations`

Exact position is private. The public pair is offset unless the seller allows the exact point.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| property_id | uuid | Yes |  | PK, FK to properties (cascade) |
| location_id | integer | No |  | FK to locations |
| district_id | integer | Yes |  | FK to districts |
| address_private | text | No |  |  |
| latitude | numeric(9,6) | No |  |  |
| longitude | numeric(9,6) | No |  |  |
| show_exact | boolean | Yes | `false` |  |
| public_latitude | numeric(9,6) | No |  |  |
| public_longitude | numeric(9,6) | No |  |  |

Rules:

- `(((latitude IS NULL) = (longitude IS NULL)))`
- `(((latitude >= ('-90')) AND (latitude <= (90))))`
- `(((longitude >= ('-180')) AND (longitude <= (180))))`

Indexes: `ix_property_locations_district btree (district_id, location_id)`

#### `property_images`

Listing photographs. Re-encoded on upload, which removes hidden location data.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| property_id | uuid | Yes |  | FK to properties (cascade) |
| blob_key | text | Yes |  | Unique |
| alt_text | text | No |  |  |
| width | integer | Yes |  |  |
| height | integer | Yes |  |  |
| sort_order | smallint | Yes | `0` |  |
| is_cover | boolean | Yes | `false` |  |
| processing_status | text | Yes | `'pending'` |  |
| uploaded_by | uuid | Yes |  | FK to users |
| created_at | timestamptz | Yes | `now()` |  |

Rules:

- `((height > 0))`
- `processing_status` is one of: `pending`, `ready`, `failed`
- `((width > 0))`

Indexes: `ix_property_images_property btree (property_id, sort_order)`; `ux_property_images_cover unique btree (property_id) WHERE is_cover`

#### `property_documents`

Private supporting documents. Only their type is ever shown publicly.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| property_id | uuid | Yes |  | FK to properties (cascade) |
| document_type | text | Yes |  |  |
| blob_key | text | Yes |  | Unique |
| original_filename | text | Yes |  |  |
| content_type | text | Yes |  |  |
| size_bytes | integer | Yes |  |  |
| sha256 | bytea | Yes |  |  |
| scan_status | text | Yes | `'pending'` |  |
| uploaded_by | uuid | Yes |  | FK to users |
| created_at | timestamptz | Yes | `now()` |  |
| delete_after | date | No |  |  |

Rules:

- `document_type` is one of: `certificate_of_title`, `registry_search`, `survey_plan`, `sale_agreement`, `lease`, `building_permit`, `valuation`, `family_consent`, `authority_to_sell`, `other`
- `scan_status` is one of: `pending`, `clean`, `infected`, `failed`
- `((size_bytes > 0))`

Indexes: `ix_property_documents_property btree (property_id)`

#### `amenities`

Fixed list of amenities used as filters.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| code | text | Yes |  | PK |
| name | text | Yes |  |  |
| applies_to | text | Yes |  |  |

Rules:

- `applies_to` is one of: `land`, `home`, `both`

#### `property_amenities`

Amenities a property has.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| property_id | uuid | Yes |  | PK, FK to properties (cascade) |
| amenity_code | text | Yes |  | PK, FK to amenities |

Indexes: `ix_property_amenities_amenity btree (amenity_code, property_id)`

#### `property_features`

Free descriptive facts, for example "Ceiling height: 3.2 m". Not used for filtering.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| property_id | uuid | Yes |  | FK to properties (cascade), Unique with label |
| label | text | Yes |  | Unique with property_id |
| value | text | Yes |  |  |
| sort_order | smallint | Yes | `0` |  |

#### `property_status_history`

Written by a trigger on every status change.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | bigint | Yes | `identity` | PK |
| property_id | uuid | Yes |  | FK to properties (cascade) |
| from_status | text | No |  |  |
| to_status | text | Yes |  |  |
| reason | text | No |  |  |
| changed_by | uuid | No |  | FK to users |
| changed_at | timestamptz | Yes | `now()` |  |

Indexes: `ix_property_history btree (property_id, changed_at)`

### Marketplace

#### `enquiries`

A buyer's interest in one property. introduced_at is KWELI's evidence of the introduction.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| reference | text | Yes | `('KW-ENQ-'\|\| lpad((nextval('enquiry_ref_seq')), 6, '0'))` | Unique |
| property_id | uuid | Yes |  | FK to properties |
| seller_id | uuid | Yes |  | FK to seller_profiles |
| buyer_user_id | uuid | No |  | FK to users |
| buyer_name | text | Yes |  |  |
| buyer_email | citext | Yes |  |  |
| buyer_phone | text | No |  |  |
| buyer_country_code | char(2) | No |  |  |
| message | text | Yes |  |  |
| status | text | Yes | `'new'` |  |
| introduced_at | timestamptz | No |  |  |
| source | text | No |  |  |
| assigned_to | uuid | No |  | FK to users |
| next_follow_up_on | date | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `(((length(message) >= 10) AND (length(message) <= 3000)))`
- `status` is one of: `new`, `contacted`, `introduced`, `viewing`, `negotiating`, `won`, `lost`, `spam`
- `(((status = ANY (ARRAY['new', 'contacted', 'lost', 'spam'])) OR (introduced_at IS NOT NULL)))`

Indexes: `ix_enquiries_buyer btree (buyer_user_id, created_at DESC)`; `ix_enquiries_email btree (buyer_email)`; `ix_enquiries_follow_up btree (next_follow_up_on) WHERE (status <> ALL (ARRAY['won', 'lost', 'spam']))`; `ix_enquiries_property btree (property_id, created_at DESC)`; `ix_enquiries_seller btree (seller_id, created_at DESC)`

#### `enquiry_status_history`

Written by a trigger on every status change.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | bigint | Yes | `identity` | PK |
| enquiry_id | uuid | Yes |  | FK to enquiries (cascade) |
| from_status | text | No |  |  |
| to_status | text | Yes |  |  |
| reason | text | No |  |  |
| changed_by | uuid | No |  | FK to users |
| changed_at | timestamptz | Yes | `now()` |  |

Indexes: `ix_enquiry_history btree (enquiry_id, changed_at)`

#### `viewing_requests`

Viewings asked for through an enquiry.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| enquiry_id | uuid | Yes |  | FK to enquiries (cascade) |
| viewing_type | text | Yes |  |  |
| proposed_times | timestamptz[] | Yes |  |  |
| confirmed_time | timestamptz | No |  |  |
| status | text | Yes | `'requested'` |  |
| outcome_notes | text | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `(((status <> ALL (ARRAY['confirmed', 'completed', 'no_show'])) OR (confirmed_time IS NOT NULL)))`
- `(((cardinality(proposed_times) >= 1) AND (cardinality(proposed_times) <= 3)))`
- `status` is one of: `requested`, `confirmed`, `completed`, `cancelled`, `no_show`
- `viewing_type` is one of: `in_person`, `video`, `representative`

Indexes: `ix_viewings_enquiry btree (enquiry_id)`

#### `favourites`

Saved properties.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| user_id | uuid | Yes |  | PK, FK to users (cascade) |
| property_id | uuid | Yes |  | PK, FK to properties (cascade) |
| created_at | timestamptz | Yes | `now()` |  |

Indexes: `ix_favourites_property btree (property_id)`

#### `saved_searches`

Stored filters, in the same form as the search address.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| user_id | uuid | Yes |  | FK to users (cascade), Unique with name |
| name | text | Yes |  | Unique with user_id |
| filters | jsonb | Yes |  |  |
| alert_frequency | text | Yes | `'none'` |  |
| last_alert_at | timestamptz | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |

Rules:

- `alert_frequency` is one of: `none`, `daily`, `weekly`

#### `property_views`

Raw views, kept 90 days. visitor_hash uses a salt that changes daily, so people cannot be followed over time.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | bigint | Yes | `identity` | PK |
| property_id | uuid | Yes |  | FK to properties (cascade) |
| viewed_at | timestamptz | Yes | `now()` |  |
| visitor_hash | bytea | Yes |  |  |
| source | text | No |  |  |
| was_featured | boolean | Yes | `false` |  |

Indexes: `ix_property_views_property btree (property_id, viewed_at)`; `ix_property_views_time btree (viewed_at)`

#### `property_view_daily`

Daily totals kept permanently for reports.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| property_id | uuid | Yes |  | PK, FK to properties (cascade) |
| day | date | Yes |  | PK |
| views | integer | Yes |  |  |
| visitors | integer | Yes |  |  |
| featured_views | integer | Yes | `0` |  |

### Verification

#### `partner_organisations`

External professionals. Empty until real partners are engaged.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| name | text | Yes |  |  |
| profession | text | Yes |  |  |
| registration_body | text | No |  |  |
| registration_number | text | No |  |  |
| is_active | boolean | Yes | `false` |  |
| created_at | timestamptz | Yes | `now()` |  |

Rules:

- `profession` is one of: `advocate`, `surveyor`, `valuer`, `inspector`

#### `partner_members`

Users who work for a partner.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| partner_id | uuid | Yes |  | PK, FK to partner_organisations (cascade) |
| user_id | uuid | Yes |  | PK, FK to users (cascade) |

#### `verification_records`

Checks on a property: who, what, when, result, limits and expiry.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| property_id | uuid | Yes |  | FK to properties |
| check_type | text | Yes |  |  |
| status | text | Yes | `'pending'` |  |
| requested_by | uuid | Yes |  | FK to users |
| assigned_to | uuid | No |  | FK to users |
| partner_id | uuid | No |  | FK to partner_organisations |
| performed_by | uuid | No |  | FK to users |
| performed_at | timestamptz | No |  |  |
| accepted_by | uuid | No |  | FK to users |
| registry_search_date | date | No |  |  |
| scope_checked | text | No |  |  |
| result_notes | text | No |  |  |
| public_summary | text | No |  |  |
| limitations | text | No |  |  |
| has_open_red_flag | boolean | Yes | `false` |  |
| valid_until | date | No |  |  |
| revoked_at | timestamptz | No |  |  |
| revoked_reason | text | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `(((status <> 'passed') OR ((performed_by IS NOT NULL) AND (performed_at IS NOT NULL) AND (scope_checked IS NOT NULL) AND (public_summary IS NOT NULL) AND (limitations IS NOT NULL) AND (valid_until IS NOT NULL) AND (NOT has_open_red_flag))))`
- `(((status <> 'passed') OR (check_type <> 'document_review') OR (registry_search_date IS NOT NULL)))`
- `(((status <> 'revoked') OR (revoked_reason IS NOT NULL)))`
- `check_type` is one of: `document_review`, `inspection`, `kweli_verified`
- `status` is one of: `pending`, `assigned`, `in_review`, `info_requested`, `passed`, `failed`, `revoked`

Indexes: `ix_verif_assigned btree (assigned_to) WHERE (status = ANY (ARRAY['assigned', 'in_review']))`; `ix_verif_current btree (property_id, check_type, valid_until) WHERE (status = 'passed')`

#### `verification_checklists`

Checklist items copied into each check when it starts, so later template changes do not alter history.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| verification_id | uuid | No |  | FK to verification_records (cascade) |
| seller_verification_id | uuid | No |  | FK to seller_verification_records (cascade) |
| item_code | text | Yes |  |  |
| item_text | text | Yes |  |  |
| is_mandatory | boolean | Yes | `true` |  |
| outcome | text | Yes | `'pending'` |  |
| notes | text | No |  |  |
| completed_by | uuid | No |  | FK to users |
| completed_at | timestamptz | No |  |  |

Rules:

- `((num_nonnulls(verification_id, seller_verification_id) = 1))`
- `outcome` is one of: `pending`, `ok`, `concern`, `fail`, `not_applicable`

Indexes: `ix_checklists_seller_verif btree (seller_verification_id)`; `ix_checklists_verif btree (verification_id)`

#### `verification_documents`

Evidence relied on by a check: an uploaded document or new evidence.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| verification_id | uuid | No |  | FK to verification_records (cascade) |
| seller_verification_id | uuid | No |  | FK to seller_verification_records (cascade) |
| property_document_id | uuid | No |  | FK to property_documents |
| seller_document_id | uuid | No |  | FK to seller_documents |
| evidence_blob_key | text | No |  |  |
| description | text | Yes |  |  |
| added_by | uuid | Yes |  | FK to users |
| created_at | timestamptz | Yes | `now()` |  |

Rules:

- `((num_nonnulls(verification_id, seller_verification_id) = 1))`
- `((num_nonnulls(property_document_id, seller_document_id, evidence_blob_key) = 1))`

Indexes: `ix_verif_docs_verif btree (verification_id)`

#### `inspection_records`

Site-visit findings, one per inspection check.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| verification_id | uuid | Yes |  | PK, FK to verification_records (cascade) |
| inspected_on | date | Yes |  |  |
| inspector_name | text | Yes |  |  |
| inspector_registration | text | No |  |  |
| measured_latitude | numeric(9,6) | No |  |  |
| measured_longitude | numeric(9,6) | No |  |  |
| location_matches | boolean | Yes |  |  |
| occupants_observed | boolean | Yes |  |  |
| boundary_marks_seen | boolean | No |  |  |
| access_notes | text | No |  |  |
| condition_notes | text | No |  |  |
| neighbours_consulted | boolean | Yes | `false` |  |

### Money

#### `commission_agreements`

Signed terms. property_id empty means the terms cover all of the seller's listings.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| seller_id | uuid | Yes |  | FK to seller_profiles |
| property_id | uuid | No |  | FK to properties |
| commission_type | text | Yes |  |  |
| percentage | numeric(6,3) | No |  |  |
| fixed_amount | numeric(18,2) | No |  |  |
| minimum_amount | numeric(18,2) | No |  |  |
| currency | char(3) | Yes | `'UGX'` | FK to currencies |
| due_event | text | Yes |  |  |
| introduction_months | smallint | Yes | `12` |  |
| tax_inclusive | boolean | Yes | `false` |  |
| signed_document_key | text | No |  |  |
| signed_on | date | No |  |  |
| starts_on | date | Yes |  |  |
| ends_on | date | No |  |  |
| status | text | Yes | `'draft'` |  |
| created_by | uuid | Yes |  | FK to users |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `(((status <> 'active') OR ((signed_on IS NOT NULL) AND (signed_document_key IS NOT NULL))))`
- `(((ends_on IS NULL) OR (ends_on >= starts_on)))`
- `commission_type` is one of: `percentage`, `fixed`, `percentage_with_minimum`
- `due_event` is one of: `sale_agreement_signed`, `transfer_completed`
- `((fixed_amount > (0)))`
- `(((introduction_months >= 1) AND (introduction_months <= 60)))`
- `((minimum_amount > (0)))`
- `(((percentage > (0)) AND (percentage <= (100))))`
- `status` is one of: `draft`, `active`, `ended`, `cancelled`
- `((((commission_type = 'percentage') AND (percentage IS NOT NULL) AND (fixed_amount IS NULL) AND (minimum_amount IS NULL)) OR ((commission_type = 'fixed') AND (fixed_amount IS NOT NULL) AND (percentage IS NULL) AND (minimum_amount IS NULL)) OR ((commission_type = 'percentage_with_minimum') AND (percentage IS NOT NULL) AND (minimum_amount IS NOT NULL) AND (fixed_amount IS NULL))))`

Indexes: `ix_agreements_seller btree (seller_id, status)`

#### `transactions`

A sale in progress or finished between buyer and seller. KWELI records it and holds none of the money.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| reference | text | Yes | `('KW-T-'\|\| lpad((nextval('transaction_ref_seq')), 6, '0'))` | Unique |
| property_id | uuid | Yes |  | FK to properties |
| seller_id | uuid | Yes |  | FK to seller_profiles |
| enquiry_id | uuid | No |  | FK to enquiries |
| commission_agreement_id | uuid | No |  | FK to commission_agreements |
| status | text | Yes | `'in_progress'` |  |
| expected_price | numeric(18,2) | No |  |  |
| sale_price | numeric(18,2) | No |  |  |
| currency | char(3) | Yes | `'UGX'` | FK to currencies |
| agreement_signed_on | date | No |  |  |
| completed_on | date | No |  |  |
| outcome_notes | text | No |  |  |
| created_by | uuid | Yes |  | FK to users |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `(((status <> 'agreement_signed') OR (agreement_signed_on IS NOT NULL)))`
- `(((status <> 'completed') OR ((completed_on IS NOT NULL) AND (sale_price IS NOT NULL))))`
- `((expected_price > (0)))`
- `((sale_price > (0)))`
- `status` is one of: `in_progress`, `agreement_signed`, `completed`, `fell_through`

Indexes: `ix_transactions_property btree (property_id)`; `ux_transactions_one_live unique btree (property_id) WHERE (status <> 'fell_through')`

#### `commission_records`

Commission for one transaction. terms_snapshot freezes the terms used.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| transaction_id | uuid | Yes |  | FK to transactions, Unique |
| commission_agreement_id | uuid | Yes |  | FK to commission_agreements |
| terms_snapshot | jsonb | Yes |  |  |
| expected_amount | numeric(18,2) | Yes |  |  |
| due_amount | numeric(18,2) | No |  |  |
| currency | char(3) | Yes |  | FK to currencies |
| status | text | Yes | `'expected'` |  |
| due_on | date | No |  |  |
| notes | text | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `(((status <> ALL (ARRAY['due', 'part_paid', 'paid'])) OR ((due_amount IS NOT NULL) AND (due_on IS NOT NULL))))`
- `((due_amount >= (0)))`
- `((expected_amount >= (0)))`
- `status` is one of: `expected`, `due`, `part_paid`, `paid`, `disputed`, `waived`, `cancelled`

Indexes: `ix_commissions_open btree (due_on) WHERE (status = ANY (ARRAY['due', 'part_paid']))`

#### `featured_listings`

Paid promotion periods. Has no link to verification.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| property_id | uuid | Yes |  | FK to properties |
| requested_by | uuid | Yes |  | FK to users |
| starts_at | timestamptz | Yes |  |  |
| ends_at | timestamptz | Yes |  |  |
| agreed_price | numeric(18,2) | Yes |  |  |
| currency | char(3) | Yes | `'UGX'` | FK to currencies |
| status | text | Yes | `'requested'` |  |
| payment_waiver_reason | text | No |  |  |
| activated_by | uuid | No |  | FK to users |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `((agreed_price >= (0)))`
- `((ends_at > starts_at))`
- `(((status <> 'active') OR (activated_by IS NOT NULL)))`
- `status` is one of: `requested`, `awaiting_payment`, `active`, `ended`, `cancelled`

Indexes: `ix_featured_active btree (ends_at) WHERE (status = 'active')`; `ux_featured_one_active unique btree (property_id) WHERE (status = 'active')`

#### `invoices`

Invoice register. fiscal_reference holds a tax-authority number if one applies.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| invoice_number | text | Yes |  | Unique |
| seller_id | uuid | Yes |  | FK to seller_profiles |
| commission_record_id | uuid | No |  | FK to commission_records |
| featured_listing_id | uuid | No |  | FK to featured_listings |
| subtotal | numeric(18,2) | Yes |  |  |
| tax_rate | numeric(5,2) | Yes | `0` |  |
| tax_amount | numeric(18,2) | Yes | `0` |  |
| total | numeric(18,2) | Yes |  |  |
| currency | char(3) | Yes |  | FK to currencies |
| fiscal_reference | text | No |  |  |
| status | text | Yes | `'draft'` |  |
| issued_on | date | No |  |  |
| due_on | date | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |
| updated_at | timestamptz | Yes | `now()` |  |

Rules:

- `((total = (subtotal + tax_amount)))`
- `((num_nonnulls(commission_record_id, featured_listing_id) = 1))`
- `(((status <> ALL (ARRAY['issued', 'paid'])) OR (issued_on IS NOT NULL)))`
- `status` is one of: `draft`, `issued`, `paid`, `void`
- `((subtotal >= (0)))`
- `((tax_amount >= (0)))`
- `(((tax_rate >= (0)) AND (tax_rate <= (100))))`

#### `payment_records`

Money paid to KWELI for commission or promotion. Never purchase money.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| commission_record_id | uuid | No |  | FK to commission_records |
| featured_listing_id | uuid | No |  | FK to featured_listings |
| invoice_id | uuid | No |  | FK to invoices |
| amount | numeric(18,2) | Yes |  |  |
| currency | char(3) | Yes |  | FK to currencies |
| method | text | Yes |  |  |
| provider | text | Yes | `'manual'` |  |
| provider_reference | text | No |  |  |
| status | text | Yes | `'pending'` |  |
| paid_at | timestamptz | No |  |  |
| confirmed_by | uuid | No |  | FK to users |
| confirmed_at | timestamptz | No |  |  |
| evidence_blob_key | text | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |

Rules:

- `((amount > (0)))`
- `((num_nonnulls(commission_record_id, featured_listing_id) = 1))`
- `(((status <> 'confirmed') OR (confirmed_at IS NOT NULL)))`
- `(((status <> 'confirmed') OR (provider <> 'manual') OR (confirmed_by IS NOT NULL)))`
- `method` is one of: `bank_transfer`, `mobile_money`, `cash`, `card`, `other`
- `status` is one of: `pending`, `confirmed`, `failed`, `refunded`

Indexes: `ix_payments_commission btree (commission_record_id)`; `ix_payments_featured btree (featured_listing_id)`; `ux_payments_provider_ref unique btree (provider, provider_reference) WHERE (provider_reference IS NOT NULL)`

### Administration

#### `notifications`

Outgoing messages and the in-app inbox. Doubles as a queue, so no message broker is needed.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| user_id | uuid | No |  | FK to users (cascade) |
| recipient | text | No |  |  |
| channel | text | Yes |  |  |
| template | text | Yes |  |  |
| payload | jsonb | Yes | `'{}'` |  |
| status | text | Yes | `'queued'` |  |
| attempts | smallint | Yes | `0` |  |
| next_attempt_at | timestamptz | Yes | `now()` |  |
| sent_at | timestamptz | No |  |  |
| read_at | timestamptz | No |  |  |
| last_error | text | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |

Rules:

- `channel` is one of: `in_app`, `email`, `sms`
- `(((user_id IS NOT NULL) OR (recipient IS NOT NULL)))`
- `status` is one of: `queued`, `sent`, `failed`, `cancelled`

Indexes: `ix_notifications_inbox btree (user_id, created_at DESC) WHERE (channel = 'in_app')`; `ix_notifications_queue btree (next_attempt_at) WHERE (status = 'queued')`

#### `audit_logs`

Append-only record of sensitive actions. actor_user_id has no foreign key so history survives account deletion.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | bigint | Yes | `identity` | PK |
| occurred_at | timestamptz | Yes | `now()` |  |
| actor_user_id | uuid | No |  |  |
| actor_role | text | No |  |  |
| action | text | Yes |  |  |
| entity_type | text | Yes |  |  |
| entity_id | text | Yes |  |  |
| before_data | jsonb | No |  |  |
| after_data | jsonb | No |  |  |
| reason | text | No |  |  |
| ip | inet | No |  |  |
| request_id | text | No |  |  |

Indexes: `ix_audit_actor btree (actor_user_id, occurred_at DESC)`; `ix_audit_entity btree (entity_type, entity_id, occurred_at DESC)`

#### `reports`

Public reports of suspicious listings. Management reports are views, not rows here.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| property_id | uuid | Yes |  | FK to properties |
| reporter_user_id | uuid | No |  | FK to users |
| reporter_email | citext | No |  |  |
| reason | text | Yes |  |  |
| details | text | No |  |  |
| status | text | Yes | `'open'` |  |
| handled_by | uuid | No |  | FK to users |
| resolution | text | No |  |  |
| created_at | timestamptz | Yes | `now()` |  |
| resolved_at | timestamptz | No |  |  |

Rules:

- `((length(details) <= 3000))`
- `reason` is one of: `fraud`, `already_sold`, `wrong_information`, `duplicate`, `offensive`, `other`
- `status` is one of: `open`, `investigating`, `upheld`, `dismissed`

Indexes: `ix_reports_open btree (created_at) WHERE (status = ANY (ARRAY['open', 'investigating']))`

#### `support_requests`

Contact form and data-rights requests.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| id | uuid | Yes | `gen_random_uuid()` | PK |
| user_id | uuid | No |  | FK to users |
| name | text | Yes |  |  |
| email | citext | Yes |  |  |
| topic | text | Yes |  |  |
| message | text | Yes |  |  |
| status | text | Yes | `'open'` |  |
| assigned_to | uuid | No |  | FK to users |
| created_at | timestamptz | Yes | `now()` |  |
| closed_at | timestamptz | No |  |  |

Rules:

- `status` is one of: `open`, `in_progress`, `closed`
- `topic` is one of: `general`, `account`, `listing`, `payment`, `data_access`, `data_deletion`, `complaint`

Indexes: `ix_support_open btree (created_at) WHERE (status <> 'closed')`

#### `platform_settings`

Operating settings that staff may change without a release.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| key | text | Yes |  | PK |
| value | jsonb | Yes |  |  |
| description | text | Yes |  |  |
| updated_by | uuid | No |  | FK to users |
| updated_at | timestamptz | Yes | `now()` |  |

#### `rate_limit_counters`

Counts login, code and enquiry attempts. Addresses are hashed. Rows older than a day are deleted.

| Column | Type | Required | Default | Key |
|---|---|---|---|---|
| bucket | text | Yes |  | PK |
| window_start | timestamptz | Yes |  | PK |
| hits | integer | Yes | `1` |  |

## 4. Views

| View | Purpose |
|---|---|
| `v_property_badges` | The four public statuses for each property, true only while current |
| `v_commission_balances` | Due, paid and outstanding per commission |
| `reporting.listings`, `reporting.enquiries`, `reporting.commissions`, `reporting.featured_revenue` | Personal-data-free views for the dashboard and Power BI |

## 5. Migration strategy

1. Models change first, then `alembic revision --autogenerate`, then **read and correct the generated file**. Autogenerate does not see triggers, views or some checks.
2. One purpose per migration, with a working downgrade where data allows.
3. Change live tables in steps: add as optional, fill, then make required. Drop old columns one release later.
4. CI runs every migration on an empty database and on a copy of the previous schema.
5. Production migrations run as a separate job before the new version receives traffic.
6. Reference data loads through repeatable seed commands, not migrations. Sample data is refused outside development.

## 6. Adding vehicles later

Property tables hold no vehicle fields, and none will be added. KWELI Motors brings `vehicles`, `vehicle_images`, `vehicle_documents` and its own checks. Shared tables (`enquiries`, `favourites`, `featured_listings`, `transactions`) gain an optional `vehicle_id`, `property_id` becomes optional, and a rule requires exactly one: `CHECK (num_nonnulls(property_id, vehicle_id) = 1)`. The payments table already uses this pattern.

## 7. Adding a country later

Insert the country, currency, regions, districts and places. Extend the `tenure` and `document_type` checks. Country-specific checklists need a country key in `platform_settings`, added when the second country is approved.

## 8. Backup and recovery

| Item | Plan |
|---|---|
| Automatic backups | Azure PostgreSQL point-in-time restore, 14 days |
| Independent copy | Weekly encrypted `pg_dump` to a separate storage account, kept 90 days |
| Files | Blob soft delete and versioning, 30 days |
| Targets | Lose at most 1 hour, restore within 8 hours (NFR-5) |
| Proof | Restore into a temporary server before launch, then every quarter. Record the time taken |

## 9. Retention [L9]

Periods are proposals for the lawyer to confirm.

| Data | Proposal |
|---|---|
| Identity documents | Until the check expires or the account closes, then a fixed period set by law |
| Transactions, invoices, payments | Tax law sets the minimum. EY reports [at least five years](https://www.ey.com/en_gl/technical/tax-alerts/uganda-issues-tax-amendment-acts-for-2026) for stamp duty records. Guidance for accountable persons says [ten years](https://fia.go.ug/wp-content/uploads/2025/10/Guidance-notes-for-real-estate-sector-June-2020.pdf) for anti-money-laundering records, if that applies (L5) |
| Raw views | 90 days, then only daily totals |
| Lost enquiries | Buyer details anonymised after 24 months |
| Audit log | 7 years |

The `delete_after` columns drive a nightly job. Deleting a user anonymises the row and keeps records that must survive.
