#!/bin/sh
# Nightly logical backup of both databases (n8n + leadpilot) into the `backups` volume,
# keeping BACKUP_KEEP_DAYS days. Runs as the `backup` service of the demo profile.
# Restore: see deploy/oracle/README.md.
set -eu
until pg_isready -q; do sleep 5; done
while true; do
  stamp=$(date -u +%Y%m%d-%H%M)
  if pg_dumpall --clean --if-exists | gzip > "/backups/leadpilot-$stamp.sql.gz.part"; then
    mv "/backups/leadpilot-$stamp.sql.gz.part" "/backups/leadpilot-$stamp.sql.gz"
    echo "backup ok: leadpilot-$stamp.sql.gz ($(du -h "/backups/leadpilot-$stamp.sql.gz" | cut -f1))"
  else
    rm -f "/backups/leadpilot-$stamp.sql.gz.part"
    echo "backup FAILED at $stamp" >&2
  fi
  find /backups -name 'leadpilot-*.sql.gz' -mtime +"${BACKUP_KEEP_DAYS:-7}" -delete
  sleep 86400
done
