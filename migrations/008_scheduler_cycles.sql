-- Historial append-only de ciclos del scheduler (relevamiento + generate_api).

CREATE TABLE scheduler_cycles (
    id BIGSERIAL PRIMARY KEY,
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    status TEXT NOT NULL,
    error TEXT,
    survey_skipped BOOLEAN NOT NULL DEFAULT false,
    survey_exit_code INTEGER,
    CONSTRAINT scheduler_cycles_status_check CHECK (
        status IN ('running', 'success', 'partial', 'failed')
    )
);

CREATE INDEX scheduler_cycles_started_at_idx ON scheduler_cycles (started_at DESC);

COMMENT ON TABLE scheduler_cycles IS
    'Una fila por ciclo del scheduler: inicio, fin, estado y error resumido.';