"""Invents many listings at once, to test search. Used by sample.py, for development only."""

from sqlalchemy import Connection, text

# The slug marks these rows, so running this again replaces them and touches nothing else
_REMOVE = "DELETE FROM properties WHERE slug LIKE 'sample-extra-%'"

_LISTINGS = """
INSERT INTO properties (slug, seller_id, created_by, category_code, status, title, description,
    location_label, price, tenure, lease_years_remaining, land_size_sqm, land_size_unit, bedrooms, bathrooms,
    is_luxury, has_title, has_encumbrances, has_occupants, published_at, expires_at)
SELECT 'sample-extra-' || n, '10000000-0000-4000-8000-000000000001', '00000000-0000-4000-8000-000000000004',
    c.code, 'published', 'Sample ' || n || ': ' || lower(c.name) || ' in ' || l.name,
    'Fictional listing for development. ' ||
        (ARRAY['Close to a tarmac road.', 'Quiet street, old trees.', 'Hilltop with a view.'])[1 + n % 3],
    l.name || ', ' || d.name,
    (CASE c.kind WHEN 'land' THEN 20 + n * 37 % 900 ELSE 150 + n * 53 % 3500 END) * 1000000.0,
    t.tenure, CASE t.tenure WHEN 'leasehold' THEN 40 + n % 50 END,
    (CASE c.kind WHEN 'land' THEN 10 + n * 7 % 400 ELSE 8 + n % 60 END) * 40.46856, 'decimal',
    CASE c.kind WHEN 'home' THEN 1 + n % 6 END, CASE c.kind WHEN 'home' THEN 1 + n % 4 END,
    c.code = 'villa' AND n % 2 = 0, true, false, n % 5 = 0,
    now() - n * interval '7 minutes', now() + interval '90 days'
FROM generate_series(1, :count) n
JOIN (SELECT code, name, kind, row_number() OVER (ORDER BY code) - 1 AS i, count(*) OVER () AS total
      FROM property_categories WHERE parent_code IS NOT NULL) c ON c.i = n % c.total
JOIN (SELECT id, name, district_id, row_number() OVER (ORDER BY id) - 1 AS i, count(*) OVER () AS total
      FROM locations) l ON l.i = (n / 3) % l.total
JOIN districts d ON d.id = l.district_id
CROSS JOIN LATERAL (SELECT (ARRAY['mailo', 'freehold', 'leasehold', 'customary'])[1 + n / 8 % 4] AS tenure) t
"""

_PLACES = """
INSERT INTO property_locations (property_id, location_id, district_id, address_private)
SELECT p.id, l.id, l.district_id, 'Fictional address'
FROM properties p JOIN locations l ON l.name = split_part(p.location_label, ',', 1)
WHERE p.slug LIKE 'sample-extra-%'
"""

_AMENITIES = """
INSERT INTO property_amenities (property_id, amenity_code)
SELECT p.id, a.code
FROM properties p JOIN property_categories c ON c.code = p.category_code
JOIN amenities a ON a.applies_to IN (c.kind, 'both')
WHERE p.slug LIKE 'sample-extra-%' AND (length(a.code) + split_part(p.slug, '-', 3)::int) % 3 = 0
"""

_CHECKS = """
INSERT INTO verification_records (property_id, check_type, status, requested_by, performed_by, performed_at,
    registry_search_date, scope_checked, public_summary, limitations, valid_until)
SELECT id, 'document_review', 'passed', '00000000-0000-4000-8000-000000000001',
    '00000000-0000-4000-8000-000000000002', now(), current_date, 'Fictional', 'Fictional check',
    'Not a guarantee of ownership', current_date + 90
FROM properties WHERE slug LIKE 'sample-extra-%' AND split_part(slug, '-', 3)::int % 5 = 0
"""


def replace_extra(connection: Connection, count: int) -> None:
    connection.execute(
        text(
            "DELETE FROM verification_records WHERE property_id IN"
            " (SELECT id FROM properties WHERE slug LIKE 'sample-extra-%')"
        )
    )
    connection.execute(text(_REMOVE))
    connection.execute(text(_LISTINGS), {"count": count})
    for statement in (_PLACES, _AMENITIES, _CHECKS):
        connection.execute(text(statement))
