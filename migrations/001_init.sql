-- Esquema append-only: los relevamientos insertan nuevas filas; no UPDATE/DELETE en tablas de dominio.

-- Ejecuciones de relevamiento (versionado lógico por run_id en tablas hijas).
CREATE TABLE survey_runs (
    id BIGSERIAL PRIMARY KEY,
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    status TEXT NOT NULL DEFAULT 'running'
        CHECK (status IN ('running', 'success', 'failed', 'cancelled')),
    config JSONB NOT NULL DEFAULT '{}'::jsonb
);

COMMENT ON TABLE survey_runs IS
    'Cada fila es un relevamiento; las versiones de contrapartes/canales referencian run_id.';

CREATE TABLE sources (
    id BIGSERIAL PRIMARY KEY,
    url TEXT NOT NULL UNIQUE,
    kind TEXT NOT NULL,
    country CHAR(2) NOT NULL,
    notes TEXT
);

COMMENT ON TABLE sources IS 'Fuentes públicas configuradas (BC, portales dev, directorios oficiales).';

CREATE INDEX idx_sources_country ON sources (country);

CREATE TABLE counterparties (
    id BIGSERIAL PRIMARY KEY,
    slug TEXT NOT NULL UNIQUE,
    country CHAR(2) NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('financial', 'management_system'))
);

COMMENT ON TABLE counterparties IS
    'Identidad estable de una contraparte; atributos variables viven en counterparty_versions.';

CREATE INDEX idx_counterparties_country_kind ON counterparties (country, kind);

CREATE TABLE counterparty_versions (
    id BIGSERIAL PRIMARY KEY,
    counterparty_id BIGINT NOT NULL REFERENCES counterparties (id),
    run_id BIGINT NOT NULL REFERENCES survey_runs (id),
    name TEXT NOT NULL,
    subtype TEXT NOT NULL CHECK (
        subtype IN (
            'bank', 'card_processor', 'wallet', 'fintech',
            'erp', 'accounting', 'invoicing', 'pos', 'other'
        )
    ),
    tax_id TEXT,
    website TEXT,
    valid_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE counterparty_versions IS
    'Snapshot de datos de contraparte por relevamiento; append-only.';

CREATE INDEX idx_counterparty_versions_cp_valid
    ON counterparty_versions (counterparty_id, valid_at DESC, id DESC);
CREATE INDEX idx_counterparty_versions_run ON counterparty_versions (run_id);

CREATE TABLE channels (
    id BIGSERIAL PRIMARY KEY,
    counterparty_id BIGINT NOT NULL REFERENCES counterparties (id),
    type TEXT NOT NULL CHECK (type IN ('api', 'email', 'sftp', 'db')),
    UNIQUE (counterparty_id, type)
);

COMMENT ON TABLE channels IS 'Un canal lógico por par (contraparte, tipo); estado en channel_versions.';

CREATE TABLE channel_versions (
    id BIGSERIAL PRIMARY KEY,
    channel_id BIGINT NOT NULL REFERENCES channels (id),
    run_id BIGINT NOT NULL REFERENCES survey_runs (id),
    status TEXT NOT NULL DEFAULT 'unknown'
        CHECK (status IN ('active', 'discontinued', 'unknown')),
    details JSONB NOT NULL DEFAULT '{}'::jsonb,
    verified_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE channel_versions IS 'Estado y metadatos del canal en un relevamiento dado.';

CREATE INDEX idx_channel_versions_ch_verified
    ON channel_versions (channel_id, verified_at DESC, id DESC);
CREATE INDEX idx_channel_versions_run ON channel_versions (run_id);

CREATE TABLE evidence (
    id BIGSERIAL PRIMARY KEY,
    subject_type TEXT NOT NULL,
    subject_version_id BIGINT NOT NULL,
    claim TEXT NOT NULL,
    source_url TEXT NOT NULL,
    fetched_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    quote TEXT,
    content_hash TEXT,
    quote_verified BOOLEAN NOT NULL DEFAULT false
);

COMMENT ON TABLE evidence IS
    'Evidencia de cada afirmación: URL + cita; sin evidencia el dato queda unknown en capas superiores.';

CREATE INDEX idx_evidence_subject ON evidence (subject_type, subject_version_id);
CREATE INDEX idx_evidence_source_url ON evidence (source_url);

CREATE TABLE change_log (
    id BIGSERIAL PRIMARY KEY,
    run_id BIGINT NOT NULL REFERENCES survey_runs (id),
    subject_type TEXT NOT NULL,
    subject_id BIGINT NOT NULL,
    change_type TEXT NOT NULL CHECK (change_type IN ('added', 'removed', 'modified')),
    before JSONB,
    after JSONB,
    detected_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE change_log IS 'Diff entre relevamientos (canal nuevo, discontinuado, etc.).';

CREATE INDEX idx_change_log_run ON change_log (run_id);
CREATE INDEX idx_change_log_subject ON change_log (subject_type, subject_id);

CREATE TABLE integration_guides (
    id BIGSERIAL PRIMARY KEY,
    channel_version_id BIGINT NOT NULL REFERENCES channel_versions (id),
    flow_markdown TEXT NOT NULL,
    code_python TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE integration_guides IS 'Guía de flujo + código tentativo para canales API.';

CREATE INDEX idx_integration_guides_cv ON integration_guides (channel_version_id, created_at DESC);

CREATE TABLE field_mappings (
    id BIGSERIAL PRIMARY KEY,
    channel_version_id BIGINT NOT NULL REFERENCES channel_versions (id),
    source_field TEXT NOT NULL,
    target_field TEXT NOT NULL,
    transform TEXT,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

COMMENT ON TABLE field_mappings IS 'Mapeo fuente → destino para correo, SFTP o BD.';

CREATE INDEX idx_field_mappings_cv ON field_mappings (channel_version_id, created_at DESC);

-- Vistas: última versión por entidad (consultas MCP y UI).
CREATE VIEW latest_counterparty_versions AS
SELECT DISTINCT ON (counterparty_id) cv.*
FROM counterparty_versions cv
ORDER BY counterparty_id, valid_at DESC, id DESC;

COMMENT ON VIEW latest_counterparty_versions IS
    'Último snapshot conocido de cada contraparte.';

CREATE VIEW latest_channel_versions AS
SELECT DISTINCT ON (channel_id) cv.*
FROM channel_versions cv
ORDER BY channel_id, verified_at DESC, id DESC;

COMMENT ON VIEW latest_channel_versions IS
    'Último estado conocido de cada canal lógico.';