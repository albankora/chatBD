-- Migration 002: tenant_schemas table
-- Stores extracted DB schemas per tenant, versioned by extraction time.
-- The most recent row per tenant is the active schema.

CREATE TABLE IF NOT EXISTS tenant_schemas (
    id           SERIAL PRIMARY KEY,
    tenant_id    VARCHAR(64)  NOT NULL DEFAULT 'default',
    schema_json  TEXT         NOT NULL,
    extracted_at TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_tenant_schemas_tenant
    ON tenant_schemas (tenant_id, extracted_at DESC);

-- MySQL equivalent:
-- CREATE TABLE IF NOT EXISTS tenant_schemas (
--     id           INT AUTO_INCREMENT PRIMARY KEY,
--     tenant_id    VARCHAR(64)  NOT NULL DEFAULT 'default',
--     schema_json  MEDIUMTEXT   NOT NULL,
--     extracted_at TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
-- );
-- CREATE INDEX idx_tenant_schemas_tenant ON tenant_schemas (tenant_id, extracted_at DESC);
