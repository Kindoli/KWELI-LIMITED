-- Indexes, triggers and views. Run by migrations/versions/0002_rules_and_views.py. Never edit after release: add a new migration.

-- Indexes: one per real query. Unique and primary keys already have theirs.
CREATE INDEX ix_user_sessions_user ON user_sessions (user_id) WHERE revoked_at IS NULL;
CREATE INDEX ix_user_tokens_lookup ON user_tokens (user_id, purpose) WHERE used_at IS NULL;
CREATE INDEX ix_seller_members_user ON seller_members (user_id);
CREATE INDEX ix_seller_documents_seller ON seller_documents (seller_id);
CREATE INDEX ix_seller_verif_current ON seller_verification_records (seller_id, valid_until) WHERE status = 'passed';
CREATE INDEX ix_seller_verif_queue ON seller_verification_records (created_at) WHERE status IN ('pending','in_review');
CREATE INDEX ix_properties_seller ON properties (seller_id, status);
CREATE INDEX ix_properties_newest ON properties (published_at DESC, id) WHERE status = 'published';
CREATE INDEX ix_properties_price ON properties (category_code, price) WHERE status = 'published';
CREATE INDEX ix_properties_queue ON properties (updated_at) WHERE status = 'submitted';
CREATE INDEX ix_properties_expiry ON properties (expires_at) WHERE status = 'published';
CREATE INDEX ix_properties_search ON properties USING gin (search_vector);
CREATE INDEX ix_properties_title_trgm ON properties USING gin (title gin_trgm_ops);
CREATE INDEX ix_property_locations_district ON property_locations (district_id, location_id);
CREATE INDEX ix_property_images_property ON property_images (property_id, sort_order);
CREATE UNIQUE INDEX ux_property_images_cover ON property_images (property_id) WHERE is_cover;
CREATE INDEX ix_property_documents_property ON property_documents (property_id);
CREATE INDEX ix_property_amenities_amenity ON property_amenities (amenity_code, property_id);
CREATE INDEX ix_property_history ON property_status_history (property_id, changed_at);
CREATE INDEX ix_enquiries_seller ON enquiries (seller_id, created_at DESC);
CREATE INDEX ix_enquiries_property ON enquiries (property_id, created_at DESC);
CREATE INDEX ix_enquiries_buyer ON enquiries (buyer_user_id, created_at DESC);
CREATE INDEX ix_enquiries_email ON enquiries (buyer_email);
CREATE INDEX ix_enquiries_follow_up ON enquiries (next_follow_up_on) WHERE status NOT IN ('won','lost','spam');
CREATE INDEX ix_enquiry_history ON enquiry_status_history (enquiry_id, changed_at);
CREATE INDEX ix_viewings_enquiry ON viewing_requests (enquiry_id);
CREATE INDEX ix_favourites_property ON favourites (property_id);
CREATE INDEX ix_property_views_time ON property_views (viewed_at);
CREATE INDEX ix_property_views_property ON property_views (property_id, viewed_at);
CREATE INDEX ix_verif_current ON verification_records (property_id, check_type, valid_until) WHERE status = 'passed';
CREATE INDEX ix_verif_assigned ON verification_records (assigned_to) WHERE status IN ('assigned','in_review');
CREATE INDEX ix_checklists_verif ON verification_checklists (verification_id);
CREATE INDEX ix_checklists_seller_verif ON verification_checklists (seller_verification_id);
CREATE INDEX ix_verif_docs_verif ON verification_documents (verification_id);
CREATE INDEX ix_agreements_seller ON commission_agreements (seller_id, status);
CREATE INDEX ix_transactions_property ON transactions (property_id);
CREATE UNIQUE INDEX ux_transactions_one_live ON transactions (property_id) WHERE status <> 'fell_through';
CREATE INDEX ix_commissions_open ON commission_records (due_on) WHERE status IN ('due','part_paid');
CREATE INDEX ix_featured_active ON featured_listings (ends_at) WHERE status = 'active';
CREATE UNIQUE INDEX ux_featured_one_active ON featured_listings (property_id) WHERE status = 'active';
CREATE INDEX ix_payments_commission ON payment_records (commission_record_id);
CREATE INDEX ix_payments_featured ON payment_records (featured_listing_id);
CREATE UNIQUE INDEX ux_payments_provider_ref ON payment_records (provider, provider_reference) WHERE provider_reference IS NOT NULL;
CREATE INDEX ix_notifications_queue ON notifications (next_attempt_at) WHERE status = 'queued';
CREATE INDEX ix_notifications_inbox ON notifications (user_id, created_at DESC) WHERE channel = 'in_app';
CREATE INDEX ix_audit_entity ON audit_logs (entity_type, entity_id, occurred_at DESC);
CREATE INDEX ix_audit_actor ON audit_logs (actor_user_id, occurred_at DESC);
CREATE INDEX ix_reports_open ON reports (created_at) WHERE status IN ('open','investigating');
CREATE INDEX ix_support_open ON support_requests (created_at) WHERE status <> 'closed';

-- updated_at
CREATE FUNCTION set_updated_at() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN NEW.updated_at := now(); RETURN NEW; END $$;
DO $$ DECLARE t text; BEGIN
  FOR t IN SELECT table_name FROM information_schema.columns
           WHERE table_schema='public' AND column_name='updated_at' AND table_name <> 'platform_settings'
  LOOP EXECUTE format('CREATE TRIGGER trg_updated_at BEFORE UPDATE ON %I FOR EACH ROW EXECUTE FUNCTION set_updated_at()', t); END LOOP;
END $$;

-- Status history. The API sets app.user_id and app.reason with set_config(..., true) in each request's transaction.
CREATE FUNCTION log_status_change() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE old_status text := CASE WHEN TG_OP = 'UPDATE' THEN OLD.status END;
BEGIN
  IF old_status IS DISTINCT FROM NEW.status THEN
    EXECUTE format('INSERT INTO %I (%I, from_status, to_status, reason, changed_by) VALUES ($1,$2,$3,$4,$5)', TG_ARGV[0], TG_ARGV[1])
    USING NEW.id, old_status, NEW.status,
          nullif(current_setting('app.reason', true), ''), nullif(current_setting('app.user_id', true), '')::uuid;
  END IF;
  RETURN NULL;
END $$;
CREATE TRIGGER trg_property_history AFTER INSERT OR UPDATE OF status ON properties
  FOR EACH ROW EXECUTE FUNCTION log_status_change('property_status_history','property_id');
CREATE TRIGGER trg_enquiry_history AFTER INSERT OR UPDATE OF status ON enquiries
  FOR EACH ROW EXECUTE FUNCTION log_status_change('enquiry_status_history','enquiry_id');

-- Audit log cannot be changed or emptied.
CREATE FUNCTION forbid_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN RAISE EXCEPTION '% is append-only', TG_TABLE_NAME; END $$;
CREATE TRIGGER trg_audit_immutable BEFORE UPDATE OR DELETE ON audit_logs FOR EACH ROW EXECUTE FUNCTION forbid_change();
CREATE TRIGGER trg_audit_no_truncate BEFORE TRUNCATE ON audit_logs FOR EACH STATEMENT EXECUTE FUNCTION forbid_change();

-- KWELI Verified: all three checks current, no open red flag, approver performed none of them.
CREATE FUNCTION guard_kweli_verified() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE s record; d record; i record;
BEGIN
  IF NEW.check_type <> 'kweli_verified' OR NEW.status <> 'passed' THEN RETURN NEW; END IF;
  SELECT v.performed_by, v.valid_until INTO s FROM seller_verification_records v JOIN properties p ON p.seller_id = v.seller_id
    WHERE p.id = NEW.property_id AND v.status = 'passed' AND v.valid_until >= current_date ORDER BY v.valid_until DESC LIMIT 1;
  SELECT performed_by, valid_until INTO d FROM verification_records
    WHERE property_id = NEW.property_id AND check_type = 'document_review' AND status = 'passed' AND valid_until >= current_date ORDER BY valid_until DESC LIMIT 1;
  SELECT performed_by, valid_until INTO i FROM verification_records
    WHERE property_id = NEW.property_id AND check_type = 'inspection' AND status = 'passed' AND valid_until >= current_date ORDER BY valid_until DESC LIMIT 1;
  IF s.valid_until IS NULL OR d.valid_until IS NULL OR i.valid_until IS NULL THEN
    RAISE EXCEPTION 'KWELI Verified needs current seller, document and inspection checks'; END IF;
  IF EXISTS (SELECT 1 FROM verification_records WHERE property_id = NEW.property_id AND has_open_red_flag) THEN
    RAISE EXCEPTION 'KWELI Verified refused: open red flag'; END IF;
  IF NEW.performed_by IN (s.performed_by, d.performed_by, i.performed_by) THEN
    RAISE EXCEPTION 'KWELI Verified must be approved by a person who performed none of the checks'; END IF;
  NEW.valid_until := least(s.valid_until, d.valid_until, i.valid_until);
  RETURN NEW;
END $$;
CREATE TRIGGER trg_guard_kweli_verified BEFORE INSERT OR UPDATE ON verification_records FOR EACH ROW EXECUTE FUNCTION guard_kweli_verified();

-- Public badge state, worked out at read time so an expired or revoked check disappears at once.
CREATE VIEW v_property_badges AS
SELECT x.property_id, x.seller_verified, x.documents_reviewed, x.independently_inspected,
       (x.kweli AND x.seller_verified AND x.documents_reviewed AND x.independently_inspected) AS kweli_verified
FROM (
  SELECT p.id AS property_id,
    EXISTS (SELECT 1 FROM seller_verification_records v WHERE v.seller_id = p.seller_id AND v.status='passed' AND v.valid_until >= current_date) AS seller_verified,
    EXISTS (SELECT 1 FROM verification_records v WHERE v.property_id = p.id AND v.check_type='document_review' AND v.status='passed' AND v.valid_until >= current_date) AS documents_reviewed,
    EXISTS (SELECT 1 FROM verification_records v WHERE v.property_id = p.id AND v.check_type='inspection' AND v.status='passed' AND v.valid_until >= current_date) AS independently_inspected,
    EXISTS (SELECT 1 FROM verification_records v WHERE v.property_id = p.id AND v.check_type='kweli_verified' AND v.status='passed' AND v.valid_until >= current_date) AS kweli
  FROM properties p) x;

CREATE VIEW v_commission_balances AS
SELECT c.id AS commission_record_id, c.transaction_id, c.currency, c.status, c.due_on, c.expected_amount, c.due_amount,
       coalesce(sum(p.amount) FILTER (WHERE p.status='confirmed'),0) AS paid_amount,
       c.due_amount - coalesce(sum(p.amount) FILTER (WHERE p.status='confirmed'),0) AS balance
FROM commission_records c LEFT JOIN payment_records p ON p.commission_record_id = c.id GROUP BY c.id;

-- Reporting views for the dashboard and Power BI. They contain no personal data.
CREATE SCHEMA reporting;
CREATE VIEW reporting.listings AS
SELECT p.id, p.reference, p.category_code, c.kind, p.status, p.price, p.currency, p.tenure, p.land_size_sqm, p.bedrooms,
       d.name AS district, l.name AS location, p.published_at, p.created_at,
       b.seller_verified, b.documents_reviewed, b.independently_inspected, b.kweli_verified
FROM properties p JOIN property_categories c ON c.code = p.category_code JOIN v_property_badges b ON b.property_id = p.id
LEFT JOIN property_locations pl ON pl.property_id = p.id LEFT JOIN districts d ON d.id = pl.district_id LEFT JOIN locations l ON l.id = pl.location_id;
CREATE VIEW reporting.enquiries AS
SELECT id, reference, property_id, seller_id, status, source, buyer_country_code, created_at, introduced_at FROM enquiries WHERE status <> 'spam';
CREATE VIEW reporting.commissions AS
SELECT b.*, t.reference AS transaction_reference, t.property_id, t.sale_price, t.completed_on FROM v_commission_balances b JOIN transactions t ON t.id = b.transaction_id;
CREATE VIEW reporting.featured_revenue AS
SELECT date_trunc('month', confirmed_at)::date AS month, currency, sum(amount) AS amount, count(*) AS payments
FROM payment_records WHERE featured_listing_id IS NOT NULL AND status = 'confirmed' GROUP BY 1,2;
