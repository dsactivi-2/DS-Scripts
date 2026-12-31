import assert from 'node:assert/strict';
import { randomUUID } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { PGlite } from '@electric-sql/pglite';

const integrations = new URL('../plugins/ds-agent-builder/integrations/', import.meta.url);
const read = (name) => readFileSync(new URL(name, integrations), 'utf8');
const install = read('n8n-rueckruf.sql');
const upgrade = read('n8n-rueckruf-upgrade.sql');
const queries = JSON.parse(read('n8n-rueckruf.json')).nodes
  .filter(node => node.type === 'n8n-nodes-base.postgres').map(node => node.parameters.query);
const v5 = '56a39869-e9e6-561a-a545-99817b3d4090'; // Worker-Kennung für praxis-a und call-bestand.
const legacy = "CHECK (regexp_like(request_id, '^[0-9a-f]{8}-[0-9a-f]{4}-5[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$'))";
const owner = 'RESET SESSION AUTHORIZATION; SET SESSION AUTHORIZATION callback_owner';
const tenant = 'RESET SESSION AUTHORIZATION; SET SESSION AUTHORIZATION "praxis-a"';

async function receipt(db, operation, call, key, expected) {
  const params = [operation, 'praxis-a', call, 'lead-17', key];
  await db.query(queries[0], params);
  assert.deepEqual((await db.query(queries[1], params)).rows, [{ status: expected, request_id: key }]);
}

test('Rückrufschema in PostgreSQL installieren und aktualisieren', async (t) => {
  const db = await PGlite.create();
  t.after(() => db.close());
  await db.exec(`CREATE ROLE callback_owner LOGIN NOSUPERUSER NOBYPASSRLS;
    CREATE ROLE "praxis-a" LOGIN NOSUPERUSER NOBYPASSRLS;
    GRANT CREATE ON DATABASE postgres TO callback_owner;`);

  const cases = [
    { name: 'Neuinstallation' },
    { name: 'Ursprüngliche Regel', previous: 'ADD CONSTRAINT requests_request_id_check ' + legacy },
    { name: 'Fehlende Regel', previous: '' },
    { name: 'Umbenannte Regel', previous: 'ADD CONSTRAINT "Alte UUID-Regel" ' + legacy },
    { name: 'Eigene UUID-Regel', previous: 'ADD CONSTRAINT eigene_uuid CHECK (length(request_id) = 36)', unknown: 'eigene_uuid' },
    { name: 'Belegter Standardname', previous: "ADD CONSTRAINT requests_request_id_check CHECK (lead_id <> '')", unknown: 'requests_request_id_check' },
  ];
  for (const { name, previous, unknown } of cases) {
    await t.test(name, async () => {
      await db.exec(owner);
      await db.exec('DROP SCHEMA IF EXISTS voice_callback CASCADE');
      await db.exec(install);
      await db.exec(`CREATE POLICY test_assignments ON voice_callback.call_leads FOR INSERT TO callback_owner
          WITH CHECK (tenant_id = 'praxis-a');
        INSERT INTO voice_callback.call_leads VALUES ('praxis-a','call-bestand','lead-17'), ('praxis-a','call-neu','lead-17');
        GRANT USAGE ON SCHEMA voice_callback TO "praxis-a";
        GRANT SELECT ON ALL TABLES IN SCHEMA voice_callback TO "praxis-a";
        GRANT INSERT (tenant_id, call_id, lead_id, request_id) ON voice_callback.requests TO "praxis-a";
        ALTER TABLE voice_callback.requests ADD CONSTRAINT eigener_anruf CHECK (call_id <> '');`);
      if (previous !== undefined) {
        await db.exec(`ALTER TABLE voice_callback.requests NO FORCE ROW LEVEL SECURITY;
          ALTER TABLE voice_callback.requests DROP CONSTRAINT requests_request_id_check;`);
        if (previous) await db.exec('ALTER TABLE voice_callback.requests ' + previous);
      }
      await db.exec(tenant);
      await receipt(db, 'request', 'call-bestand', v5, 'recorded');
      const oldRow = "SELECT * FROM voice_callback.requests WHERE call_id = 'call-bestand'";
      const saved = (await db.query(oldRow)).rows;
      await db.exec(owner);
      if (unknown) {
        const constraints = "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid='voice_callback.requests'::regclass ORDER BY conname";
        const before = (await db.query(constraints)).rows;
        await assert.rejects(db.exec(upgrade), { message: new RegExp(unknown) });
        await db.exec('ROLLBACK');
        assert.deepEqual((await db.query(constraints)).rows, before);
        assert.equal((await db.query("SELECT row_security_active('voice_callback.requests') AS active")).rows[0].active, false);
      } else {
        if (previous !== undefined) {
          await db.exec(upgrade);
          const id = "SELECT oid FROM pg_constraint WHERE conrelid='voice_callback.requests'::regclass AND conname='requests_request_id_check'";
          const installed = (await db.query(id)).rows;
          await db.exec(upgrade);
          assert.deepEqual((await db.query(id)).rows, installed);
        }
        assert.equal((await db.query("SELECT row_security_active('voice_callback.requests') AS active")).rows[0].active, true);
        const checks = await db.query("SELECT conname FROM pg_constraint WHERE conrelid='voice_callback.requests'::regclass AND contype='c' ORDER BY conname");
        assert.deepEqual(checks.rows.map(row => row.conname), ['eigener_anruf', 'requests_request_id_check']);
        await db.exec(tenant);
        const v4 = randomUUID();
        await receipt(db, 'status', 'call-neu', v4, 'absent');
        await receipt(db, 'request', 'call-neu', v4, 'recorded');
        await receipt(db, 'request', 'call-neu', v4, 'recorded');
        await receipt(db, 'status', 'call-neu', v4, 'recorded');
        assert.equal((await db.query('SELECT count(*)::int AS n FROM voice_callback.requests')).rows[0].n, 2);
      }
      await db.exec(tenant);
      await receipt(db, 'status', 'call-bestand', v5, 'recorded');
      assert.deepEqual((await db.query(oldRow)).rows, saved);
    });
  }
});
