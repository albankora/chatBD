-- Migration 003: inference_failures table
-- Logs SQL that failed execution dry-run at inference time.
-- Use these rows to identify gaps in training data and add manual pairs.

CREATE TABLE IF NOT EXISTS inference_failures (
    id         SERIAL PRIMARY KEY,
    tenant_id  VARCHAR(64) NOT NULL DEFAULT 'default',
    sql        TEXT        NOT NULL,
    error      TEXT        NOT NULL,
    created_at TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_inference_failures_tenant
    ON inference_failures (tenant_id, created_at DESC);

-- MySQL equivalent:
-- CREATE TABLE IF NOT EXISTS inference_failures (
--     id         INT AUTO_INCREMENT PRIMARY KEY,
--     tenant_id  VARCHAR(64) NOT NULL DEFAULT 'default',
--     sql        TEXT        NOT NULL,
--     error      TEXT        NOT NULL,
--     created_at TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP
-- );
-- CREATE INDEX idx_inference_failures_tenant ON inference_failures (tenant_id, created_at DESC);
