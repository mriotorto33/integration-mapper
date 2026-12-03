#!/usr/bin/env bash
# Crea el rol de solo lectura para MCP en el primer arranque del volumen de datos.
set -euo pipefail

if [ -z "${MCP_DB_USER:-}" ]; then
  echo "01_readonly_role.sh: falta la variable de entorno MCP_DB_USER (rol de solo lectura para MCP)." >&2
  exit 1
fi
if [ -z "${MCP_DB_PASSWORD:-}" ]; then
  echo "01_readonly_role.sh: falta la variable de entorno MCP_DB_PASSWORD." >&2
  exit 1
fi
if [ -z "${POSTGRES_USER:-}" ] || [ -z "${POSTGRES_DB:-}" ]; then
  echo "01_readonly_role.sh: faltan POSTGRES_USER o POSTGRES_DB." >&2
  exit 1
fi

escape_sql_literal() {
  printf "%s" "$1" | sed "s/'/''/g"
}

PW_SQL=$(escape_sql_literal "${MCP_DB_PASSWORD}")

psql -v ON_ERROR_STOP=1 --username "${POSTGRES_USER}" --dbname "${POSTGRES_DB}" <<EOSQL
DO \$\$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_catalog.pg_roles WHERE rolname = '${MCP_DB_USER}') THEN
    EXECUTE format('CREATE ROLE %I WITH LOGIN PASSWORD %L', '${MCP_DB_USER}', '${PW_SQL}');
  ELSE
    EXECUTE format('ALTER ROLE %I WITH LOGIN PASSWORD %L', '${MCP_DB_USER}', '${PW_SQL}');
  END IF;
END
\$\$;

GRANT CONNECT ON DATABASE ${POSTGRES_DB} TO ${MCP_DB_USER};
GRANT USAGE ON SCHEMA public TO ${MCP_DB_USER};
GRANT SELECT ON ALL TABLES IN SCHEMA public TO ${MCP_DB_USER};
ALTER DEFAULT PRIVILEGES FOR ROLE ${POSTGRES_USER} IN SCHEMA public
  GRANT SELECT ON TABLES TO ${MCP_DB_USER};
EOSQL