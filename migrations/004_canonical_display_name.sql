-- Nombre mostrado: prioridad registry > evidence > resto; a igualdad, más reciente.

DROP VIEW IF EXISTS latest_counterparty_versions;
CREATE VIEW latest_counterparty_versions AS
WITH version_priority AS (
    SELECT
        cv.id,
        cv.counterparty_id,
        cc.canonical_id,
        cv.run_id,
        cv.name,
        cv.subtype,
        cv.tax_id,
        cv.website,
        cv.valid_at,
        COALESCE(
            MAX(
                CASE
                    WHEN s.kind = 'registry' THEN 3
                    WHEN s.kind = 'evidence' THEN 2
                    ELSE 1
                END
            ),
            1
        ) AS source_priority
    FROM counterparty_versions cv
    JOIN counterparties_canonical cc ON cc.id = cv.counterparty_id
    LEFT JOIN evidence e
        ON e.subject_type = 'counterparty_version'
       AND e.subject_version_id = cv.id
    LEFT JOIN sources s ON s.url = e.source_url
    GROUP BY
        cv.id,
        cv.counterparty_id,
        cc.canonical_id,
        cv.run_id,
        cv.name,
        cv.subtype,
        cv.tax_id,
        cv.website,
        cv.valid_at
)
SELECT DISTINCT ON (canonical_id)
    id,
    counterparty_id,
    canonical_id,
    run_id,
    name,
    subtype,
    tax_id,
    website,
    valid_at
FROM version_priority
ORDER BY canonical_id, source_priority DESC, valid_at DESC, id DESC;

COMMENT ON VIEW latest_counterparty_versions IS
    'Snapshot visible por contraparte canónica; nombre según prioridad de fuente.';