-- Aktualisiert das Rückrufschema aus Builder 1.2.0 und 1.3.0.
BEGIN;
SET LOCAL search_path = voice_callback, pg_catalog;

ALTER TABLE call_leads FORCE ROW LEVEL SECURITY;
ALTER TABLE requests FORCE ROW LEVEL SECURITY;
ALTER TABLE requests
    DROP CONSTRAINT requests_request_id_check,
    ADD CONSTRAINT requests_request_id_check
        CHECK (regexp_like(request_id, '^[0-9a-f]{8}-[0-9a-f]{4}-[45][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$'));

COMMIT;
