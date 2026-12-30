-- KWELI database schema, PostgreSQL 16 or later. Design reference; Alembic becomes the source of truth in Phase 2.
-- Conventions: UUID keys for anything visible outside; NUMERIC money; TIMESTAMPTZ stored in UTC;
-- text + CHECK instead of ENUM types, because adding a value is then a simple migration.
CREATE EXTENSION IF NOT EXISTS citext;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

CREATE SEQUENCE property_ref_seq; CREATE SEQUENCE enquiry_ref_seq; CREATE SEQUENCE transaction_ref_seq;

-- ========== GEOGRAPHY ==========
CREATE TABLE currencies (
  code char(3) PRIMARY KEY,
  name text NOT NULL,
  minor_units smallint NOT NULL DEFAULT 2 CHECK (minor_units BETWEEN 0 AND 4)
);
COMMENT ON TABLE currencies IS 'Currencies and how many decimals each uses. UGX uses none.';

CREATE TABLE countries (
  code char(2) PRIMARY KEY,
  name text NOT NULL UNIQUE,
  default_currency char(3) NOT NULL REFERENCES currencies,
  phone_prefix text NOT NULL,
  timezone text NOT NULL,
  is_active boolean NOT NULL DEFAULT false
);
COMMENT ON TABLE countries IS 'Markets. Only active countries appear to users.';

CREATE TABLE regions (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  country_code char(2) NOT NULL REFERENCES countries,
  code text NOT NULL,
  name text NOT NULL,
  UNIQUE (country_code, code)
);
COMMENT ON TABLE regions IS 'First administrative level, for example Central.';

CREATE TABLE districts (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  region_id integer NOT NULL REFERENCES regions,
  code text NOT NULL UNIQUE,
  name text NOT NULL,
  slug text NOT NULL,
  is_launch_area boolean NOT NULL DEFAULT false,
  UNIQUE (region_id, slug)
);
COMMENT ON TABLE districts IS 'Second administrative level: district in Uganda, county in Kenya.';

CREATE TABLE cities (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  district_id integer NOT NULL REFERENCES districts,
  name text NOT NULL,
  slug text NOT NULL,
  UNIQUE (district_id, slug)
);
COMMENT ON TABLE cities IS 'City, municipality or town within a district.';

CREATE TABLE locations (
  id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  district_id integer NOT NULL REFERENCES districts,
  city_id integer REFERENCES cities,
  name text NOT NULL,
  slug text NOT NULL,
  is_popular boolean NOT NULL DEFAULT false,
  intro_text text,
  UNIQUE (district_id, slug)
);
COMMENT ON TABLE locations IS 'Neighbourhoods buyers search for. Each can have a landing page.';

-- ========== USERS ==========
CREATE TABLE users (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email citext NOT NULL UNIQUE,
  full_name text NOT NULL CHECK (length(full_name) BETWEEN 2 AND 120),
  phone text CHECK (phone ~ '^\+[1-9][0-9]{7,14}$'),
  password_hash text NOT NULL,
  country_code char(2),
  email_verified_at timestamptz,
  phone_verified_at timestamptz,
  mfa_secret_encrypted bytea,
  mfa_enabled_at timestamptz,
  status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','suspended','deleted')),
  status_reason text,
  last_login_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE users IS 'Every person who can log in. country_code is where the person lives, so it may be any country and has no foreign key.';

CREATE TABLE user_roles (
  user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE,
  role text NOT NULL CHECK (role IN ('buyer','seller','partner','reviewer','finance','admin')),
  granted_by uuid REFERENCES users,
  granted_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, role)
);
COMMENT ON TABLE user_roles IS 'Roles held by each user. A user may hold several.';

CREATE TABLE user_sessions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE,
  token_hash bytea NOT NULL UNIQUE,
  mfa_passed boolean NOT NULL DEFAULT false,
  ip inet,
  user_agent text,
  created_at timestamptz NOT NULL DEFAULT now(),
  last_seen_at timestamptz NOT NULL DEFAULT now(),
  expires_at timestamptz NOT NULL,
  revoked_at timestamptz
);
COMMENT ON TABLE user_sessions IS 'Server-side sessions. Only a SHA-256 hash of the cookie token is stored.';

CREATE TABLE user_tokens (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE,
  purpose text NOT NULL CHECK (purpose IN ('verify_email','verify_phone','reset_password')),
  token_hash bytea NOT NULL,
  attempts smallint NOT NULL DEFAULT 0,
  expires_at timestamptz NOT NULL,
  used_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE user_tokens IS 'Single-use links and one-time codes.';

CREATE TABLE consent_records (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES users ON DELETE SET NULL,
  email citext,
  purpose text NOT NULL CHECK (purpose IN ('terms','privacy','marketing','cross_border','analytics')),
  document_version text NOT NULL,
  granted boolean NOT NULL,
  recorded_at timestamptz NOT NULL DEFAULT now(),
  CHECK (user_id IS NOT NULL OR email IS NOT NULL OR purpose = 'analytics')
);
COMMENT ON TABLE consent_records IS 'Evidence of what a person accepted, which version, and when.';

CREATE TABLE seller_profiles (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  category text NOT NULL CHECK (category IN ('individual_owner','landowner','agent','agency','developer')),
  display_name text NOT NULL,
  slug text NOT NULL UNIQUE,
  legal_name text NOT NULL,
  registration_number text,
  tax_identifier text,
  licence_number text,
  licence_authority text,
  licence_expires_on date,
  country_code char(2) NOT NULL REFERENCES countries,
  bio text,
  logo_blob_key text,
  contact_email citext NOT NULL,
  contact_phone text NOT NULL,
  status text NOT NULL DEFAULT 'active' CHECK (status IN ('active','suspended','closed')),
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE seller_profiles IS 'The selling party: a person or a business. Public fields are display_name, slug, category, bio and logo only.';

CREATE TABLE seller_members (
  seller_id uuid NOT NULL REFERENCES seller_profiles ON DELETE CASCADE,
  user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE,
  permission text NOT NULL CHECK (permission IN ('owner','manager','agent')),
  added_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (seller_id, user_id)
);
COMMENT ON TABLE seller_members IS 'Who may act for a seller. Agents manage only listings assigned to them.';

CREATE TABLE seller_documents (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  seller_id uuid NOT NULL REFERENCES seller_profiles ON DELETE CASCADE,
  document_type text NOT NULL CHECK (document_type IN ('national_id','passport','company_certificate','tax_certificate','licence','authority_letter','other')),
  blob_key text NOT NULL UNIQUE,
  original_filename text NOT NULL,
  content_type text NOT NULL,
  size_bytes integer NOT NULL CHECK (size_bytes > 0),
  sha256 bytea NOT NULL,
  scan_status text NOT NULL DEFAULT 'pending' CHECK (scan_status IN ('pending','clean','infected','failed')),
  uploaded_by uuid NOT NULL REFERENCES users,
  created_at timestamptz NOT NULL DEFAULT now(),
  delete_after date
);
COMMENT ON TABLE seller_documents IS 'Private identity and business documents. Never public.';

CREATE TABLE seller_verification_records (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  seller_id uuid NOT NULL REFERENCES seller_profiles,
  status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','in_review','info_requested','passed','failed','revoked')),
  submitted_by uuid NOT NULL REFERENCES users,
  performed_by uuid REFERENCES users,
  performed_at timestamptz,
  scope_checked text,
  result_notes text,
  limitations text,
  valid_until date,
  revoked_at timestamptz,
  revoked_reason text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (status <> 'passed' OR (performed_by IS NOT NULL AND performed_at IS NOT NULL AND scope_checked IS NOT NULL AND limitations IS NOT NULL AND valid_until IS NOT NULL)),
  CHECK (status <> 'revoked' OR revoked_reason IS NOT NULL)
);
COMMENT ON TABLE seller_verification_records IS 'Checks on the seller. Deliberately separate from property checks.';

-- ========== PROPERTIES ==========
CREATE TABLE property_categories (
  code text PRIMARY KEY,
  parent_code text REFERENCES property_categories,
  name text NOT NULL,
  kind text NOT NULL CHECK (kind IN ('land','home')),
  sort_order smallint NOT NULL DEFAULT 0,
  is_active boolean NOT NULL DEFAULT true
);
COMMENT ON TABLE property_categories IS 'Land and home categories. kind decides which fields a listing needs.';

CREATE TABLE properties (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  reference text NOT NULL UNIQUE DEFAULT 'KW-P-' || lpad(nextval('property_ref_seq')::text, 6, '0'),
  slug text UNIQUE,
  seller_id uuid NOT NULL REFERENCES seller_profiles,
  assigned_user_id uuid REFERENCES users,
  created_by uuid NOT NULL REFERENCES users,
  category_code text NOT NULL REFERENCES property_categories,
  status text NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','submitted','changes_requested','published','paused','under_offer','sold','withdrawn','expired','rejected')),
  title text CHECK (length(title) <= 120),
  description text CHECK (length(description) <= 6000),
  location_label text,
  price numeric(18,2) CHECK (price > 0),
  currency char(3) NOT NULL DEFAULT 'UGX' REFERENCES currencies,
  is_negotiable boolean NOT NULL DEFAULT false,
  tenure text CHECK (tenure IN ('mailo','freehold','leasehold','customary')),
  lease_years_remaining smallint CHECK (lease_years_remaining BETWEEN 1 AND 999),
  land_size_sqm numeric(14,2) CHECK (land_size_sqm > 0),
  land_size_unit text CHECK (land_size_unit IN ('acre','decimal','sqm','hectare')),
  bedrooms smallint CHECK (bedrooms BETWEEN 0 AND 50),
  bathrooms smallint CHECK (bathrooms BETWEEN 0 AND 50),
  floor_area_sqm numeric(12,2) CHECK (floor_area_sqm > 0),
  year_built smallint CHECK (year_built BETWEEN 1850 AND 2100),
  condition text CHECK (condition IN ('new','excellent','good','needs_work','under_construction')),
  is_luxury boolean NOT NULL DEFAULT false,
  has_title boolean,
  title_reference_encrypted bytea,
  no_title_reason text,
  has_encumbrances boolean,
  encumbrance_details text,
  has_occupants boolean,
  occupant_details text,
  commission_waiver_reason text,
  commission_waived_by uuid REFERENCES users,
  staff_hold boolean NOT NULL DEFAULT false,
  published_at timestamptz,
  expires_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  search_vector tsvector GENERATED ALWAYS AS (
    setweight(to_tsvector('english', coalesce(title,'')), 'A') ||
    setweight(to_tsvector('simple', coalesce(location_label,'')), 'A') ||
    setweight(to_tsvector('english', coalesce(description,'')), 'B')) STORED,
  CHECK ((commission_waiver_reason IS NULL) = (commission_waived_by IS NULL)),
  CONSTRAINT complete_unless_draft CHECK (status IN ('draft','withdrawn') OR (
    title IS NOT NULL AND description IS NOT NULL AND slug IS NOT NULL AND price IS NOT NULL AND tenure IS NOT NULL
    AND has_title IS NOT NULL AND has_encumbrances IS NOT NULL AND has_occupants IS NOT NULL)),
  CONSTRAINT no_title_explained CHECK (status IN ('draft','withdrawn') OR has_title OR no_title_reason IS NOT NULL),
  CONSTRAINT lease_needs_years CHECK (status IN ('draft','withdrawn') OR tenure <> 'leasehold' OR lease_years_remaining IS NOT NULL),
  CONSTRAINT published_has_dates CHECK (status <> 'published' OR (published_at IS NOT NULL AND expires_at IS NOT NULL))
);
COMMENT ON TABLE properties IS 'Land and homes for sale. Contains no vehicle attributes.';

CREATE TABLE property_locations (
  property_id uuid PRIMARY KEY REFERENCES properties ON DELETE CASCADE,
  location_id integer REFERENCES locations,
  district_id integer NOT NULL REFERENCES districts,
  address_private text,
  latitude numeric(9,6) CHECK (latitude BETWEEN -90 AND 90),
  longitude numeric(9,6) CHECK (longitude BETWEEN -180 AND 180),
  show_exact boolean NOT NULL DEFAULT false,
  public_latitude numeric(9,6),
  public_longitude numeric(9,6),
  CHECK ((latitude IS NULL) = (longitude IS NULL))
);
COMMENT ON TABLE property_locations IS 'Exact position is private. The public pair is offset unless the seller allows the exact point.';

CREATE TABLE property_images (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id uuid NOT NULL REFERENCES properties ON DELETE CASCADE,
  blob_key text NOT NULL UNIQUE,
  alt_text text,
  width integer NOT NULL CHECK (width > 0),
  height integer NOT NULL CHECK (height > 0),
  sort_order smallint NOT NULL DEFAULT 0,
  is_cover boolean NOT NULL DEFAULT false,
  processing_status text NOT NULL DEFAULT 'pending' CHECK (processing_status IN ('pending','ready','failed')),
  uploaded_by uuid NOT NULL REFERENCES users,
  created_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE property_images IS 'Listing photographs. Re-encoded on upload, which removes hidden location data.';

CREATE TABLE property_documents (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id uuid NOT NULL REFERENCES properties ON DELETE CASCADE,
  document_type text NOT NULL CHECK (document_type IN ('certificate_of_title','registry_search','survey_plan','sale_agreement','lease','building_permit','valuation','family_consent','authority_to_sell','other')),
  blob_key text NOT NULL UNIQUE,
  original_filename text NOT NULL,
  content_type text NOT NULL,
  size_bytes integer NOT NULL CHECK (size_bytes > 0),
  sha256 bytea NOT NULL,
  scan_status text NOT NULL DEFAULT 'pending' CHECK (scan_status IN ('pending','clean','infected','failed')),
  uploaded_by uuid NOT NULL REFERENCES users,
  created_at timestamptz NOT NULL DEFAULT now(),
  delete_after date
);
COMMENT ON TABLE property_documents IS 'Private supporting documents. Only their type is ever shown publicly.';

CREATE TABLE amenities (
  code text PRIMARY KEY,
  name text NOT NULL,
  applies_to text NOT NULL CHECK (applies_to IN ('land','home','both'))
);
COMMENT ON TABLE amenities IS 'Fixed list of amenities used as filters.';

CREATE TABLE property_amenities (
  property_id uuid NOT NULL REFERENCES properties ON DELETE CASCADE,
  amenity_code text NOT NULL REFERENCES amenities,
  PRIMARY KEY (property_id, amenity_code)
);
COMMENT ON TABLE property_amenities IS 'Amenities a property has.';

CREATE TABLE property_features (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id uuid NOT NULL REFERENCES properties ON DELETE CASCADE,
  label text NOT NULL,
  value text NOT NULL,
  sort_order smallint NOT NULL DEFAULT 0,
  UNIQUE (property_id, label)
);
COMMENT ON TABLE property_features IS 'Free descriptive facts, for example "Ceiling height: 3.2 m". Not used for filtering.';

CREATE TABLE property_status_history (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  property_id uuid NOT NULL REFERENCES properties ON DELETE CASCADE,
  from_status text,
  to_status text NOT NULL,
  reason text,
  changed_by uuid REFERENCES users,
  changed_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE property_status_history IS 'Written by a trigger on every status change.';

-- ========== MARKETPLACE ==========
CREATE TABLE enquiries (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  reference text NOT NULL UNIQUE DEFAULT 'KW-ENQ-' || lpad(nextval('enquiry_ref_seq')::text, 6, '0'),
  property_id uuid NOT NULL REFERENCES properties,
  seller_id uuid NOT NULL REFERENCES seller_profiles,
  buyer_user_id uuid REFERENCES users ON DELETE SET NULL,
  buyer_name text NOT NULL,
  buyer_email citext NOT NULL,
  buyer_phone text,
  buyer_country_code char(2),
  message text NOT NULL CHECK (length(message) BETWEEN 10 AND 3000),
  status text NOT NULL DEFAULT 'new' CHECK (status IN ('new','contacted','introduced','viewing','negotiating','won','lost','spam')),
  introduced_at timestamptz,
  source text,
  assigned_to uuid REFERENCES users,
  next_follow_up_on date,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT introduced_has_date CHECK (status IN ('new','contacted','lost','spam') OR introduced_at IS NOT NULL)
);
COMMENT ON TABLE enquiries IS 'A buyer''s interest in one property. introduced_at is KWELI''s evidence of the introduction.';

CREATE TABLE enquiry_status_history (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  enquiry_id uuid NOT NULL REFERENCES enquiries ON DELETE CASCADE,
  from_status text,
  to_status text NOT NULL,
  reason text,
  changed_by uuid REFERENCES users,
  changed_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE enquiry_status_history IS 'Written by a trigger on every status change.';

CREATE TABLE viewing_requests (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  enquiry_id uuid NOT NULL REFERENCES enquiries ON DELETE CASCADE,
  viewing_type text NOT NULL CHECK (viewing_type IN ('in_person','video','representative')),
  proposed_times timestamptz[] NOT NULL CHECK (cardinality(proposed_times) BETWEEN 1 AND 3),
  confirmed_time timestamptz,
  status text NOT NULL DEFAULT 'requested' CHECK (status IN ('requested','confirmed','completed','cancelled','no_show')),
  outcome_notes text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (status NOT IN ('confirmed','completed','no_show') OR confirmed_time IS NOT NULL)
);
COMMENT ON TABLE viewing_requests IS 'Viewings asked for through an enquiry.';

CREATE TABLE favourites (
  user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE,
  property_id uuid NOT NULL REFERENCES properties ON DELETE CASCADE,
  created_at timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, property_id)
);
COMMENT ON TABLE favourites IS 'Saved properties.';

CREATE TABLE saved_searches (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE,
  name text NOT NULL,
  filters jsonb NOT NULL,
  alert_frequency text NOT NULL DEFAULT 'none' CHECK (alert_frequency IN ('none','daily','weekly')),
  last_alert_at timestamptz,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (user_id, name)
);
COMMENT ON TABLE saved_searches IS 'Stored filters, in the same form as the search address.';

CREATE TABLE property_views (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  property_id uuid NOT NULL REFERENCES properties ON DELETE CASCADE,
  viewed_at timestamptz NOT NULL DEFAULT now(),
  visitor_hash bytea NOT NULL,
  source text,
  was_featured boolean NOT NULL DEFAULT false
);
COMMENT ON TABLE property_views IS 'Raw views, kept 90 days. visitor_hash uses a salt that changes daily, so people cannot be followed over time.';

CREATE TABLE property_view_daily (
  property_id uuid NOT NULL REFERENCES properties ON DELETE CASCADE,
  day date NOT NULL,
  views integer NOT NULL,
  visitors integer NOT NULL,
  featured_views integer NOT NULL DEFAULT 0,
  PRIMARY KEY (property_id, day)
);
COMMENT ON TABLE property_view_daily IS 'Daily totals kept permanently for reports.';

-- ========== VERIFICATION ==========
CREATE TABLE partner_organisations (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  profession text NOT NULL CHECK (profession IN ('advocate','surveyor','valuer','inspector')),
  registration_body text,
  registration_number text,
  is_active boolean NOT NULL DEFAULT false,
  created_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE partner_organisations IS 'External professionals. Empty until real partners are engaged.';

CREATE TABLE partner_members (
  partner_id uuid NOT NULL REFERENCES partner_organisations ON DELETE CASCADE,
  user_id uuid NOT NULL REFERENCES users ON DELETE CASCADE,
  PRIMARY KEY (partner_id, user_id)
);
COMMENT ON TABLE partner_members IS 'Users who work for a partner.';

CREATE TABLE verification_records (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id uuid NOT NULL REFERENCES properties,
  check_type text NOT NULL CHECK (check_type IN ('document_review','inspection','kweli_verified')),
  status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','assigned','in_review','info_requested','passed','failed','revoked')),
  requested_by uuid NOT NULL REFERENCES users,
  assigned_to uuid REFERENCES users,
  partner_id uuid REFERENCES partner_organisations,
  performed_by uuid REFERENCES users,
  performed_at timestamptz,
  accepted_by uuid REFERENCES users,
  registry_search_date date,
  scope_checked text,
  result_notes text,
  public_summary text,
  limitations text,
  has_open_red_flag boolean NOT NULL DEFAULT false,
  valid_until date,
  revoked_at timestamptz,
  revoked_reason text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (status <> 'passed' OR (performed_by IS NOT NULL AND performed_at IS NOT NULL AND scope_checked IS NOT NULL AND public_summary IS NOT NULL AND limitations IS NOT NULL AND valid_until IS NOT NULL AND NOT has_open_red_flag)),
  CHECK (status <> 'passed' OR check_type <> 'document_review' OR registry_search_date IS NOT NULL),
  CHECK (status <> 'revoked' OR revoked_reason IS NOT NULL)
);
COMMENT ON TABLE verification_records IS 'Checks on a property: who, what, when, result, limits and expiry.';

CREATE TABLE verification_checklists (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  verification_id uuid REFERENCES verification_records ON DELETE CASCADE,
  seller_verification_id uuid REFERENCES seller_verification_records ON DELETE CASCADE,
  item_code text NOT NULL,
  item_text text NOT NULL,
  is_mandatory boolean NOT NULL DEFAULT true,
  outcome text NOT NULL DEFAULT 'pending' CHECK (outcome IN ('pending','ok','concern','fail','not_applicable')),
  notes text,
  completed_by uuid REFERENCES users,
  completed_at timestamptz,
  CHECK (num_nonnulls(verification_id, seller_verification_id) = 1)
);
COMMENT ON TABLE verification_checklists IS 'Checklist items copied into each check when it starts, so later template changes do not alter history.';

CREATE TABLE verification_documents (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  verification_id uuid REFERENCES verification_records ON DELETE CASCADE,
  seller_verification_id uuid REFERENCES seller_verification_records ON DELETE CASCADE,
  property_document_id uuid REFERENCES property_documents ON DELETE RESTRICT,
  seller_document_id uuid REFERENCES seller_documents ON DELETE RESTRICT,
  evidence_blob_key text,
  description text NOT NULL,
  added_by uuid NOT NULL REFERENCES users,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (num_nonnulls(verification_id, seller_verification_id) = 1),
  CHECK (num_nonnulls(property_document_id, seller_document_id, evidence_blob_key) = 1)
);
COMMENT ON TABLE verification_documents IS 'Evidence relied on by a check: an uploaded document or new evidence.';

CREATE TABLE inspection_records (
  verification_id uuid PRIMARY KEY REFERENCES verification_records ON DELETE CASCADE,
  inspected_on date NOT NULL,
  inspector_name text NOT NULL,
  inspector_registration text,
  measured_latitude numeric(9,6),
  measured_longitude numeric(9,6),
  location_matches boolean NOT NULL,
  occupants_observed boolean NOT NULL,
  boundary_marks_seen boolean,
  access_notes text,
  condition_notes text,
  neighbours_consulted boolean NOT NULL DEFAULT false
);
COMMENT ON TABLE inspection_records IS 'Site-visit findings, one per inspection check.';

-- ========== MONEY ==========
CREATE TABLE commission_agreements (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  seller_id uuid NOT NULL REFERENCES seller_profiles,
  property_id uuid REFERENCES properties,
  commission_type text NOT NULL CHECK (commission_type IN ('percentage','fixed','percentage_with_minimum')),
  percentage numeric(6,3) CHECK (percentage > 0 AND percentage <= 100),
  fixed_amount numeric(18,2) CHECK (fixed_amount > 0),
  minimum_amount numeric(18,2) CHECK (minimum_amount > 0),
  currency char(3) NOT NULL DEFAULT 'UGX' REFERENCES currencies,
  due_event text NOT NULL CHECK (due_event IN ('sale_agreement_signed','transfer_completed')),
  introduction_months smallint NOT NULL DEFAULT 12 CHECK (introduction_months BETWEEN 1 AND 60),
  tax_inclusive boolean NOT NULL DEFAULT false,
  signed_document_key text,
  signed_on date,
  starts_on date NOT NULL,
  ends_on date,
  status text NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','active','ended','cancelled')),
  created_by uuid NOT NULL REFERENCES users,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT terms_match_type CHECK (
    (commission_type = 'percentage' AND percentage IS NOT NULL AND fixed_amount IS NULL AND minimum_amount IS NULL) OR
    (commission_type = 'fixed' AND fixed_amount IS NOT NULL AND percentage IS NULL AND minimum_amount IS NULL) OR
    (commission_type = 'percentage_with_minimum' AND percentage IS NOT NULL AND minimum_amount IS NOT NULL AND fixed_amount IS NULL)),
  CHECK (status <> 'active' OR (signed_on IS NOT NULL AND signed_document_key IS NOT NULL)),
  CHECK (ends_on IS NULL OR ends_on >= starts_on)
);
COMMENT ON TABLE commission_agreements IS 'Signed terms. property_id empty means the terms cover all of the seller''s listings.';

CREATE TABLE transactions (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  reference text NOT NULL UNIQUE DEFAULT 'KW-T-' || lpad(nextval('transaction_ref_seq')::text, 6, '0'),
  property_id uuid NOT NULL REFERENCES properties,
  seller_id uuid NOT NULL REFERENCES seller_profiles,
  enquiry_id uuid REFERENCES enquiries,
  commission_agreement_id uuid REFERENCES commission_agreements,
  status text NOT NULL DEFAULT 'in_progress' CHECK (status IN ('in_progress','agreement_signed','completed','fell_through')),
  expected_price numeric(18,2) CHECK (expected_price > 0),
  sale_price numeric(18,2) CHECK (sale_price > 0),
  currency char(3) NOT NULL DEFAULT 'UGX' REFERENCES currencies,
  agreement_signed_on date,
  completed_on date,
  outcome_notes text,
  created_by uuid NOT NULL REFERENCES users,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (status <> 'agreement_signed' OR agreement_signed_on IS NOT NULL),
  CHECK (status <> 'completed' OR (completed_on IS NOT NULL AND sale_price IS NOT NULL))
);
COMMENT ON TABLE transactions IS 'A sale in progress or finished between buyer and seller. KWELI records it and holds none of the money.';

CREATE TABLE commission_records (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  transaction_id uuid NOT NULL UNIQUE REFERENCES transactions,
  commission_agreement_id uuid NOT NULL REFERENCES commission_agreements,
  terms_snapshot jsonb NOT NULL,
  expected_amount numeric(18,2) NOT NULL CHECK (expected_amount >= 0),
  due_amount numeric(18,2) CHECK (due_amount >= 0),
  currency char(3) NOT NULL REFERENCES currencies,
  status text NOT NULL DEFAULT 'expected' CHECK (status IN ('expected','due','part_paid','paid','disputed','waived','cancelled')),
  due_on date,
  notes text,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (status NOT IN ('due','part_paid','paid') OR (due_amount IS NOT NULL AND due_on IS NOT NULL))
);
COMMENT ON TABLE commission_records IS 'Commission for one transaction. terms_snapshot freezes the terms used.';

CREATE TABLE featured_listings (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id uuid NOT NULL REFERENCES properties,
  requested_by uuid NOT NULL REFERENCES users,
  starts_at timestamptz NOT NULL,
  ends_at timestamptz NOT NULL,
  agreed_price numeric(18,2) NOT NULL CHECK (agreed_price >= 0),
  currency char(3) NOT NULL DEFAULT 'UGX' REFERENCES currencies,
  status text NOT NULL DEFAULT 'requested' CHECK (status IN ('requested','awaiting_payment','active','ended','cancelled')),
  payment_waiver_reason text,
  activated_by uuid REFERENCES users,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (ends_at > starts_at),
  CHECK (status <> 'active' OR activated_by IS NOT NULL)
);
COMMENT ON TABLE featured_listings IS 'Paid promotion periods. Has no link to verification.';

CREATE TABLE invoices (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  invoice_number text NOT NULL UNIQUE,
  seller_id uuid NOT NULL REFERENCES seller_profiles,
  commission_record_id uuid REFERENCES commission_records,
  featured_listing_id uuid REFERENCES featured_listings,
  subtotal numeric(18,2) NOT NULL CHECK (subtotal >= 0),
  tax_rate numeric(5,2) NOT NULL DEFAULT 0 CHECK (tax_rate BETWEEN 0 AND 100),
  tax_amount numeric(18,2) NOT NULL DEFAULT 0 CHECK (tax_amount >= 0),
  total numeric(18,2) NOT NULL,
  currency char(3) NOT NULL REFERENCES currencies,
  fiscal_reference text,
  status text NOT NULL DEFAULT 'draft' CHECK (status IN ('draft','issued','paid','void')),
  issued_on date,
  due_on date,
  created_at timestamptz NOT NULL DEFAULT now(),
  updated_at timestamptz NOT NULL DEFAULT now(),
  CHECK (total = subtotal + tax_amount),
  CHECK (num_nonnulls(commission_record_id, featured_listing_id) = 1),
  CHECK (status NOT IN ('issued','paid') OR issued_on IS NOT NULL)
);
COMMENT ON TABLE invoices IS 'Invoice register. fiscal_reference holds a tax-authority number if one applies.';

CREATE TABLE payment_records (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  commission_record_id uuid REFERENCES commission_records,
  featured_listing_id uuid REFERENCES featured_listings,
  invoice_id uuid REFERENCES invoices,
  amount numeric(18,2) NOT NULL CHECK (amount > 0),
  currency char(3) NOT NULL REFERENCES currencies,
  method text NOT NULL CHECK (method IN ('bank_transfer','mobile_money','cash','card','other')),
  provider text NOT NULL DEFAULT 'manual',
  provider_reference text,
  status text NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','confirmed','failed','refunded')),
  paid_at timestamptz,
  confirmed_by uuid REFERENCES users,
  confirmed_at timestamptz,
  evidence_blob_key text,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (num_nonnulls(commission_record_id, featured_listing_id) = 1),
  CHECK (status <> 'confirmed' OR confirmed_at IS NOT NULL),
  CHECK (status <> 'confirmed' OR provider <> 'manual' OR confirmed_by IS NOT NULL)
);
COMMENT ON TABLE payment_records IS 'Money paid to KWELI for commission or promotion. Never purchase money.';

-- ========== ADMINISTRATION ==========
CREATE TABLE notifications (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES users ON DELETE CASCADE,
  recipient text,
  channel text NOT NULL CHECK (channel IN ('in_app','email','sms')),
  template text NOT NULL,
  payload jsonb NOT NULL DEFAULT '{}',
  status text NOT NULL DEFAULT 'queued' CHECK (status IN ('queued','sent','failed','cancelled')),
  attempts smallint NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  sent_at timestamptz,
  read_at timestamptz,
  last_error text,
  created_at timestamptz NOT NULL DEFAULT now(),
  CHECK (user_id IS NOT NULL OR recipient IS NOT NULL)
);
COMMENT ON TABLE notifications IS 'Outgoing messages and the in-app inbox. Doubles as a queue, so no message broker is needed.';

CREATE TABLE audit_logs (
  id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  occurred_at timestamptz NOT NULL DEFAULT now(),
  actor_user_id uuid,
  actor_role text,
  action text NOT NULL,
  entity_type text NOT NULL,
  entity_id text NOT NULL,
  before_data jsonb,
  after_data jsonb,
  reason text,
  ip inet,
  request_id text
);
COMMENT ON TABLE audit_logs IS 'Append-only record of sensitive actions. actor_user_id has no foreign key so history survives account deletion.';

CREATE TABLE reports (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  property_id uuid NOT NULL REFERENCES properties,
  reporter_user_id uuid REFERENCES users ON DELETE SET NULL,
  reporter_email citext,
  reason text NOT NULL CHECK (reason IN ('fraud','already_sold','wrong_information','duplicate','offensive','other')),
  details text CHECK (length(details) <= 3000),
  status text NOT NULL DEFAULT 'open' CHECK (status IN ('open','investigating','upheld','dismissed')),
  handled_by uuid REFERENCES users,
  resolution text,
  created_at timestamptz NOT NULL DEFAULT now(),
  resolved_at timestamptz
);
COMMENT ON TABLE reports IS 'Public reports of suspicious listings. Management reports are views, not rows here.';

CREATE TABLE support_requests (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES users ON DELETE SET NULL,
  name text NOT NULL,
  email citext NOT NULL,
  topic text NOT NULL CHECK (topic IN ('general','account','listing','payment','data_access','data_deletion','complaint')),
  message text NOT NULL,
  status text NOT NULL DEFAULT 'open' CHECK (status IN ('open','in_progress','closed')),
  assigned_to uuid REFERENCES users,
  created_at timestamptz NOT NULL DEFAULT now(),
  closed_at timestamptz
);
COMMENT ON TABLE support_requests IS 'Contact form and data-rights requests.';

CREATE TABLE platform_settings (
  key text PRIMARY KEY,
  value jsonb NOT NULL,
  description text NOT NULL,
  updated_by uuid REFERENCES users,
  updated_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON TABLE platform_settings IS 'Operating settings that staff may change without a release.';

CREATE UNLOGGED TABLE rate_limit_counters (
  bucket text NOT NULL,
  window_start timestamptz NOT NULL,
  hits integer NOT NULL DEFAULT 1,
  PRIMARY KEY (bucket, window_start)
);
COMMENT ON TABLE rate_limit_counters IS 'Counts login, code and enquiry attempts. Addresses are hashed. Rows older than a day are deleted.';
