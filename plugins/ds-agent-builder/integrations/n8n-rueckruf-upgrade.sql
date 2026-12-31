-- Aktualisiert das Rückrufschema aus Builder 1.2.0 und 1.3.0.
BEGIN;
SET LOCAL search_path = pg_catalog, pg_temp;

-- Serialisiert die Katalogprüfung mit anderen Upgrades und konkurrierender DDL.
-- Gewöhnliche Schreibzugriffe sind bis zu einem tatsächlich nötigen ALTER TABLE möglich.
LOCK TABLE voice_callback.call_leads, voice_callback.requests IN SHARE UPDATE EXCLUSIVE MODE;
DO $upgrade$
DECLARE
    uuid_pattern CONSTANT text := '^[0-9a-f]{8}-[0-9a-f]{4}-[45][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$';
    uuid_check CONSTANT text := format('CHECK (regexp_like(request_id, %L::text))', uuid_pattern);
    legacy_check CONSTANT text := replace(uuid_check, '[45]', '5');
    approval_setting text;
    approved_legacy_names text[];
    current_check_installed boolean := false;
    candidate record;
BEGIN
    IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid = 'voice_callback.call_leads'::regclass) THEN
        ALTER TABLE voice_callback.call_leads FORCE ROW LEVEL SECURITY;
    END IF;
    IF NOT (SELECT relforcerowsecurity FROM pg_class WHERE oid = 'voice_callback.requests'::regclass) THEN
        ALTER TABLE voice_callback.requests FORCE ROW LEVEL SECURITY;
    END IF;

    FOR candidate IN
        SELECT c.conname, pg_get_constraintdef(c.oid) AS definition,
               obj_description(c.oid, 'pg_constraint') AS annotation
        FROM pg_constraint AS c
        JOIN pg_attribute AS a ON a.attrelid = c.conrelid AND a.attname = 'request_id'
        WHERE c.conrelid = 'voice_callback.requests'::regclass
          AND (c.conname = 'requests_request_id_check' OR (c.contype = 'c' AND a.attnum = ANY(c.conkey)))
    LOOP
        IF candidate.definition = uuid_check THEN
            current_check_installed := true;
        ELSIF candidate.definition = legacy_check THEN
            IF candidate.conname <> 'requests_request_id_check' THEN
                IF approved_legacy_names IS NULL THEN
                    approval_setting := current_setting('voice_callback.legacy_uuid_constraints', true);
                    BEGIN
                        approved_legacy_names := CASE
                            WHEN left(regexp_replace(approval_setting, '^[[:space:]]+', ''), 1) IN ('{', '[')
                                THEN approval_setting::text[]
                            WHEN approval_setting ~ '[^[:space:]]' THEN ARRAY[approval_setting]
                            ELSE ARRAY[]::text[]
                        END;
                        IF array_ndims(approved_legacy_names) > 1 OR EXISTS (
                            SELECT FROM unnest(approved_legacy_names) AS item(name)
                            WHERE name IS NULL OR name !~ '[^[:space:]]'
                        ) THEN
                            RAISE invalid_parameter_value;
                        END IF;
                    EXCEPTION WHEN data_exception THEN
                        RAISE EXCEPTION 'Ungültiges Format für voice_callback.legacy_uuid_constraints'
                            USING ERRCODE = '22023',
                                  DETAIL = 'Erwartet wird ein exakter Regelname oder ein eindimensionales Textarray ohne NULL oder leere Namen.',
                                  HINT = format('SET voice_callback.legacy_uuid_constraints = %L', ARRAY[candidate.conname::text]);
                    END;
                END IF;
                IF array_position(approved_legacy_names, candidate.conname::text) IS NULL THEN
                    RAISE EXCEPTION 'UUIDv5-Regel % auf voice_callback.requests benötigt eine Freigabe', candidate.conname
                        USING DETAIL = candidate.definition,
                              HINT = format('SET voice_callback.legacy_uuid_constraints = %L', ARRAY[candidate.conname::text]);
                END IF;
            END IF;
            EXECUTE format('ALTER TABLE voice_callback.requests DROP CONSTRAINT IF EXISTS %1$I, ADD CONSTRAINT %1$I %2$s',
                           candidate.conname, uuid_check);
            IF candidate.annotation IS NOT NULL THEN
                EXECUTE format('COMMENT ON CONSTRAINT %I ON voice_callback.requests IS %L', candidate.conname, candidate.annotation);
            END IF;
            current_check_installed := true;
        ELSE
            RAISE EXCEPTION 'Unbekannte Tabellenregel % auf voice_callback.requests', candidate.conname
                USING DETAIL = candidate.definition,
                      HINT = 'Gleiche die Betreiberregel vor dem Upgrade mit der UUIDv4/v5-Prüfung ab.';
        END IF;
    END LOOP;
    IF NOT current_check_installed THEN
        EXECUTE format('ALTER TABLE voice_callback.requests ADD CONSTRAINT requests_request_id_check %s', uuid_check);
    END IF;
END
$upgrade$;

COMMIT;
