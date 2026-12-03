-- Alias, fusiones y resolución canónica (solo agrega; dominio sigue append-only).

ALTER TABLE counterparties DROP CONSTRAINT IF EXISTS counterparties_slug_key;
CREATE UNIQUE INDEX IF NOT EXISTS idx_counterparties_country_slug
    ON counterparties (country, slug);

CREATE TABLE counterparty_aliases (
    id BIGSERIAL PRIMARY KEY,
    counterparty_id BIGINT NOT NULL REFERENCES counterparties (id),
    alias TEXT NOT NULL,
    alias_normalizado TEXT NOT NULL,
    source_url TEXT,
    run_id BIGINT REFERENCES survey_runs (id),
    valid_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_counterparty_aliases_cp ON counterparty_aliases (counterparty_id);
CREATE INDEX idx_counterparty_aliases_norm ON counterparty_aliases (alias_normalizado);
CREATE UNIQUE INDEX idx_counterparty_aliases_unique
    ON counterparty_aliases (counterparty_id, alias_normalizado);

COMMENT ON TABLE counterparty_aliases IS
    'Nombres alternativos observados para una contraparte canónica.';

CREATE TABLE counterparty_merges (
    id BIGSERIAL PRIMARY KEY,
    merged_id BIGINT NOT NULL REFERENCES counterparties (id),
    canonical_id BIGINT NOT NULL REFERENCES counterparties (id),
    reason TEXT NOT NULL,
    run_id BIGINT REFERENCES survey_runs (id),
    valid_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  CHECK (merged_id <> canonical_id)
);

CREATE INDEX idx_counterparty_merges_merged ON counterparty_merges (merged_id, valid_at DESC);
CREATE INDEX idx_counterparty_merges_canonical ON counterparty_merges (canonical_id);

COMMENT ON TABLE counterparty_merges IS
    'Redirección de contrapartes duplicadas hacia la canónica; sin DELETE.';

CREATE VIEW counterparty_merges_latest AS
SELECT DISTINCT ON (merged_id)
    merged_id,
    canonical_id,
    reason,
    run_id,
    valid_at
FROM counterparty_merges
ORDER BY merged_id, valid_at DESC, id DESC;

CREATE VIEW counterparties_canonical AS
SELECT
    c.id,
    COALESCE(m.canonical_id, c.id) AS canonical_id,
    c.slug,
    c.country,
    c.kind
FROM counterparties c
LEFT JOIN counterparty_merges_latest m ON m.merged_id = c.id;

DROP VIEW IF EXISTS latest_counterparty_versions;
CREATE VIEW latest_counterparty_versions AS
SELECT DISTINCT ON (cc.canonical_id)
    cv.id,
    cv.counterparty_id,
    cc.canonical_id,
    cv.run_id,
    cv.name,
    cv.subtype,
    cv.tax_id,
    cv.website,
    cv.valid_at
FROM counterparty_versions cv
JOIN counterparties_canonical cc ON cc.id = cv.counterparty_id
ORDER BY cc.canonical_id, cv.valid_at DESC, cv.id DESC;

COMMENT ON VIEW latest_counterparty_versions IS
    'Último snapshot por contraparte canónica (agrupa fusiones).';

DROP VIEW IF EXISTS latest_channel_versions;
CREATE VIEW latest_channel_versions AS
SELECT DISTINCT ON (cc.canonical_id, ch.type)
    chv.id,
    chv.channel_id,
    ch.id AS counterparty_id,
    cc.canonical_id,
    ch.type,
    chv.run_id,
    chv.status,
    chv.details,
    chv.verified_at
FROM channel_versions chv
JOIN channels ch ON ch.id = chv.channel_id
JOIN counterparties_canonical cc ON cc.id = ch.counterparty_id
ORDER BY cc.canonical_id, ch.type, chv.verified_at DESC, chv.id DESC;

COMMENT ON VIEW latest_channel_versions IS
    'Último estado de canal por par (contraparte canónica, tipo).';