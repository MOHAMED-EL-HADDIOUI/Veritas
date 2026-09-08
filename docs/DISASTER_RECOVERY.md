# Disaster Recovery
1. `make backup` → backup-veritas.tar.gz (sqlite, objectstore/, datasets/, model config).
2. Simulate: stop stack, delete data, restore tarball, `make up`.
3. Verify: `GET /v1/system/integrity` must report ok:true; spot-check answers replay.
4. RPO/RTO: local dev — backup before upgrades; prod — schedule postgres base backups + WAL, neo4j dump, minio replication (see scripts/backup.py).
Audit logs are never auto-deleted by retention.
