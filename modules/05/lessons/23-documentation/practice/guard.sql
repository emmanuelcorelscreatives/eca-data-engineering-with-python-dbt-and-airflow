-- Include inside each bounded transaction, never use as permission for a shared DB.
SET LOCAL lock_timeout = '3s';
SET LOCAL statement_timeout = '10s';
DO $$
BEGIN
    IF current_database() <> 'retail' OR inet_client_addr() IS NOT NULL
       OR current_user <> session_user
       OR current_user <> (SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = current_database())
       OR shobj_description((SELECT oid FROM pg_database WHERE datname = current_database()), 'pg_database')
          IS DISTINCT FROM 'lesson23-disposable-training-only' THEN
        RAISE EXCEPTION 'Requires marked learner-owned disposable retail database over private Unix socket';
    END IF;
END $$;
