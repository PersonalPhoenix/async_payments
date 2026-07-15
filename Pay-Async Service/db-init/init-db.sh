#!/bin/sh
set -e

# Run commands using psql as the postgres user
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<-EOSQL
    -- Create DB_ADMIN_USER if it doesn't exist
    DO \$\$
    BEGIN
        IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '$DB_ADMIN_USER') THEN
            CREATE USER "$DB_ADMIN_USER" WITH PASSWORD '$DB_ADMIN_PASSWORD';
        END IF;
    END
    \$\$;

    -- Create DB_USER (service user) if it doesn't exist
    DO \$\$
    BEGIN
        IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '$DB_USER') THEN
            CREATE USER "$DB_USER" WITH PASSWORD '$DB_PASSWORD';
        END IF;
    END
    \$\$;

    -- Grant CONNECT privilege on the database to both users
    GRANT CONNECT ON DATABASE "$POSTGRES_DB" TO "$DB_ADMIN_USER";
    GRANT CONNECT ON DATABASE "$POSTGRES_DB" TO "$DB_USER";

    -- Set the database owner to DB_ADMIN_USER so it can perform schema modifications
    ALTER DATABASE "$POSTGRES_DB" OWNER TO "$DB_ADMIN_USER";

    -- Grant schema permissions
    GRANT USAGE, CREATE ON SCHEMA public TO "$DB_ADMIN_USER";
    GRANT USAGE ON SCHEMA public TO "$DB_USER";

    -- Set up default privileges for future objects created by DB_ADMIN_USER
    ALTER DEFAULT PRIVILEGES FOR ROLE "$DB_ADMIN_USER" IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO "$DB_USER";
    ALTER DEFAULT PRIVILEGES FOR ROLE "$DB_ADMIN_USER" IN SCHEMA public GRANT USAGE, SELECT, UPDATE ON SEQUENCES TO "$DB_USER";
    ALTER DEFAULT PRIVILEGES FOR ROLE "$DB_ADMIN_USER" IN SCHEMA public GRANT EXECUTE ON FUNCTIONS TO "$DB_USER";
    ALTER DEFAULT PRIVILEGES FOR ROLE "$DB_ADMIN_USER" IN SCHEMA public GRANT EXECUTE ON ROUTINES TO "$DB_USER";

    -- Also grant privileges on existing tables, sequences, functions, routines (if any exist)
    GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO "$DB_USER";
    GRANT USAGE, SELECT, UPDATE ON ALL SEQUENCES IN SCHEMA public TO "$DB_USER";
    GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO "$DB_USER";
    GRANT EXECUTE ON ALL ROUTINES IN SCHEMA public TO "$DB_USER";
EOSQL
