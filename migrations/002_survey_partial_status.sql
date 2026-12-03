-- Permite marcar relevamientos cortados por topes de páginas o tokens.

ALTER TABLE survey_runs DROP CONSTRAINT IF EXISTS survey_runs_status_check;
ALTER TABLE survey_runs
    ADD CONSTRAINT survey_runs_status_check
    CHECK (status IN (
        'running',
        'success',
        'failed',
        'cancelled',
        'completed_partial'
    ));