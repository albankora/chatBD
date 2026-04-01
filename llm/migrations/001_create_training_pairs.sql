-- Migration 001: training_pairs table
-- Supports multi-tenancy via tenant_id (default 'default' for single-tenant setups)

CREATE TABLE IF NOT EXISTS training_pairs (
    id         SERIAL PRIMARY KEY,          -- use AUTO_INCREMENT for MySQL
    tenant_id  VARCHAR(64)  NOT NULL DEFAULT 'default',
    question   TEXT         NOT NULL,
    sql        TEXT         NOT NULL,
    source     VARCHAR(32)  NOT NULL DEFAULT 'generated',  -- 'generated' | 'manual' | 'imported'
    created_at TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_training_pairs_tenant
    ON training_pairs (tenant_id);

-- MySQL equivalent (comment out the above and use this instead):
-- CREATE TABLE IF NOT EXISTS training_pairs (
--     id         INT AUTO_INCREMENT PRIMARY KEY,
--     tenant_id  VARCHAR(64)  NOT NULL DEFAULT 'default',
--     question   TEXT         NOT NULL,
--     sql        TEXT         NOT NULL,
--     source     VARCHAR(32)  NOT NULL DEFAULT 'generated',
--     created_at TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
--     updated_at TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
-- );
-- CREATE INDEX idx_training_pairs_tenant ON training_pairs (tenant_id);
