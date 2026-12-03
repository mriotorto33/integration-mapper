-- URLs de evidencia sin fila en sources: mismo host que una fuente conocida (preferir registry).

INSERT INTO sources (url, kind, country, notes)
SELECT
    m.source_url,
    COALESCE(h.kind, 'evidence'),
    COALESCE(
        h.country,
        (
            SELECT c.country
            FROM evidence e2
            JOIN counterparty_versions cv
              ON cv.id = e2.subject_version_id
             AND e2.subject_type = 'counterparty_version'
            JOIN counterparties c ON c.id = cv.counterparty_id
            WHERE e2.source_url = m.source_url
            LIMIT 1
        ),
        'UY'
    ),
    '[hija, migrada]'
FROM (
    SELECT DISTINCT e.source_url
    FROM evidence e
    WHERE NOT EXISTS (SELECT 1 FROM sources s WHERE s.url = e.source_url)
) AS m
LEFT JOIN LATERAL (
    SELECT s.kind, s.country
    FROM sources s
    WHERE lower(split_part(split_part(s.url, '://', 2), '/', 1))
        = lower(split_part(split_part(m.source_url, '://', 2), '/', 1))
    ORDER BY CASE WHEN s.kind = 'registry' THEN 0 ELSE 1 END, s.id
    LIMIT 1
) AS h ON TRUE
ON CONFLICT (url) DO NOTHING;