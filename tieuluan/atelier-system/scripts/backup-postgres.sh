#!/usr/bin/env sh
set -eu
: "${DATABASE_URL_PG:?Set a PostgreSQL libpq connection URL}"
backup_file="${1:-atelier-$(date -u +%Y%m%dT%H%M%SZ).dump}"
pg_dump --format=custom --file="$backup_file" "$DATABASE_URL_PG"
printf 'Backup written to %s\n' "$backup_file"
# Restore into a separate database, verify counts/invariants and reconcile remote
# payments before enabling workers. RPO/RTO targets require measured restore drills.
