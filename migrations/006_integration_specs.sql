CREATE TABLE integration_specs (
    id BIGSERIAL PRIMARY KEY,
    source_id TEXT NOT NULL,
    source_url TEXT NOT NULL,
    version INTEGER NOT NULL,
    content_hash TEXT NOT NULL,
    spec JSONB NOT NULL,
    verified_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE UNIQUE INDEX integration_specs_source_hash ON integration_specs (source_id, content_hash);
CREATE INDEX integration_specs_source_id ON integration_specs (source_id, version DESC);

COMMENT ON TABLE integration_specs IS
    'Especificaciones de integración (p. ej. API) versionadas por fuente y hash de contenido.';