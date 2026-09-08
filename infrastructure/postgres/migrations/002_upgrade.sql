ALTER TABLE documents ADD COLUMN IF NOT EXISTS tenant_id TEXT DEFAULT 'default';
ALTER TABLE sources ADD COLUMN IF NOT EXISTS type TEXT DEFAULT 'document';
ALTER TABLE sources ADD COLUMN IF NOT EXISTS uri TEXT DEFAULT '';
ALTER TABLE claims ADD COLUMN IF NOT EXISTS tenant_id TEXT DEFAULT 'default';
ALTER TABLE evidence ADD COLUMN IF NOT EXISTS tenant_id TEXT DEFAULT 'default';
ALTER TABLE review_tasks ADD COLUMN IF NOT EXISTS tenant_id TEXT DEFAULT 'default';
ALTER TABLE review_tasks ADD COLUMN IF NOT EXISTS payload JSONB DEFAULT '{}';
ALTER TABLE audit_logs ADD COLUMN IF NOT EXISTS tenant_id TEXT DEFAULT 'default';
CREATE TABLE IF NOT EXISTS answers(id TEXT PRIMARY KEY, tenant_id TEXT DEFAULT 'default', question TEXT, decision TEXT, confidence FLOAT, latency_ms FLOAT, cost_usd FLOAT, model TEXT, payload JSONB DEFAULT '{}', created_at TIMESTAMPTZ DEFAULT now());
