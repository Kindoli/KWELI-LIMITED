-- Remembers that a person registered to sell, so the website can guide them.
ALTER TABLE users ADD COLUMN wants_to_sell boolean NOT NULL DEFAULT false;

-- The price at the last approval. Small price changes are compared with it, so they cannot add up unseen.
ALTER TABLE properties ADD COLUMN reviewed_price numeric(18,2) CHECK (reviewed_price > 0);
