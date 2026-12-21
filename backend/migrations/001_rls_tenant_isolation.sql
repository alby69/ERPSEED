-- Fase 8.1: Row-Level Security on every table carrying a tenant_id column.
--
-- Apply with the migration role (owner / BYPASSRLS), never with the application
-- role. The application role must not be superuser and must not have BYPASSRLS.
-- Re-running this migration is safe: policies are replaced, not duplicated.
--
-- The application sets app.tenant_id per transaction via set_config(..., true);
-- when no tenant is resolved the sentinel -1 makes every policy fail closed.

DO $$
DECLARE
    tbl record;
BEGIN
    FOR tbl IN
        SELECT c.table_name
        FROM information_schema.columns c
        WHERE c.table_schema = 'public'
          AND c.column_name = 'tenant_id'
          AND c.data_type IN ('integer', 'bigint')
        GROUP BY c.table_name
        ORDER BY c.table_name
    LOOP
        EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', tbl.table_name);
        EXECUTE format('ALTER TABLE public.%I FORCE ROW LEVEL SECURITY', tbl.table_name);
        EXECUTE format('DROP POLICY IF EXISTS tenant_isolation ON public.%I', tbl.table_name);
        EXECUTE format(
            'CREATE POLICY tenant_isolation ON public.%I '
            'FOR ALL TO PUBLIC '
            'USING (tenant_id = NULLIF(current_setting(''app.tenant_id'', true), '''')::integer) '
            'WITH CHECK (tenant_id = NULLIF(current_setting(''app.tenant_id'', true), '''')::integer)',
            tbl.table_name
        );
    END LOOP;
END $$;
