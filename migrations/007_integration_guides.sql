-- Extiende integration_guides (001) con metadatos del generador API; no redefine la tabla.

ALTER TABLE integration_guides ADD COLUMN IF NOT EXISTS source_id TEXT;
ALTER TABLE integration_guides ADD COLUMN IF NOT EXISTS spec_version INTEGER;
ALTER TABLE integration_guides ADD COLUMN IF NOT EXISTS content_hash TEXT;
ALTER TABLE integration_guides ADD COLUMN IF NOT EXISTS slug TEXT;

CREATE UNIQUE INDEX IF NOT EXISTS integration_guides_source_hash
    ON integration_guides (source_id, content_hash)
    WHERE content_hash IS NOT NULL;

COMMENT ON COLUMN integration_guides.source_id IS 'Id en config/sources.yaml del spec API.';
COMMENT ON COLUMN integration_guides.spec_version IS 'Versión de integration_specs usada al generar.';
COMMENT ON COLUMN integration_guides.content_hash IS 'Hash de flow_markdown + code_python para deduplicar.';
COMMENT ON COLUMN integration_guides.slug IS 'Directorio bajo integrations/api/.';