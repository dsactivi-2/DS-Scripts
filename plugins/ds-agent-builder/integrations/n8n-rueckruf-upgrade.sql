-- Aktualisiert das Rückrufschema aus Builder 1.2.0 und 1.3.0.
BEGIN;
SET LOCAL search_path = pg_catalog, voice_callback;

ALTER TABLE call_leads FORCE ROW LEVEL SECURITY;
ALTER TABLE requests FORCE ROW LEVEL SECURITY;
DO $upgrade$
DECLARE
    uuid_pattern CONSTANT text := '^[0-9a-f]{8}-[0-9a-f]{4}-[45][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$';
    uuid_check CONSTANT text := format('CHECK (regexp_like(request_id, %L::text))', uuid_pattern);
    current_check_installed boolean := false;
    candidate record;
BEGIN
    -- Nur die ausgelieferten UUID-Prüfungen ersetzen, auch wenn sie umbenannt wurden.
    FOR candidate IN
        SELECT c.conname, pg_get_constraintdef(c.oid) AS definition
        FROM pg_constraint AS c
        JOIN pg_attribute AS a ON a.attrelid = c.conrelid AND a.attname = 'request_id'
        WHERE c.conrelid = 'voice_callback.requests'::regclass
          AND (c.conname = 'requests_request_id_check' OR (c.contype = 'c' AND a.attnum = ANY(c.conkey)))
    LOOP
        IF candidate.definition NOT IN (uuid_check, replace(uuid_check, '[45]', '5')) THEN
            RAISE EXCEPTION 'Unbekannte Tabellenregel % auf voice_callback.requests', candidate.conname
                USING DETAIL = candidate.definition,
                      HINT = 'Gleiche die Betreiberregel vor dem Upgrade mit der UUIDv4/v5-Prüfung ab.';
        ELSIF candidate.conname = 'requests_request_id_check' AND candidate.definition = uuid_check THEN
            current_check_installed := true;
        ELSE
            EXECUTE format('ALTER TABLE voice_callback.requests DROP CONSTRAINT IF EXISTS %I', candidate.conname);
        END IF;
    END LOOP;
    IF NOT current_check_installed THEN
        EXECUTE format('ALTER TABLE voice_callback.requests ADD CONSTRAINT requests_request_id_check %s', uuid_check);
    END IF;
END
$upgrade$;

COMMIT;
