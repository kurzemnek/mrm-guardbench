-- Money Spine Schema (MRM v2.0 Six-Stage Canonical Ledger)
-- Architecture: Machine-Readable Marketing by Valery Kurzemnek (https://kurzemnek.ru/method)

CREATE TABLE IF NOT EXISTS spend (
    date TEXT NOT NULL,
    campaign_id TEXT NOT NULL,
    ad_group TEXT NOT NULL,
    creative_id TEXT NOT NULL,
    impressions INTEGER NOT NULL DEFAULT 0,
    clicks INTEGER NOT NULL DEFAULT 0,
    spend_gross REAL NOT NULL DEFAULT 0.0,
    synced_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS visits (
    visit_id TEXT PRIMARY KEY,
    visited_at TEXT NOT NULL,
    person_hmac TEXT NOT NULL,
    campaign_id TEXT,
    creative_id TEXT,
    utm_source TEXT,
    utm_campaign TEXT
);

CREATE TABLE IF NOT EXISTS leads (
    lead_id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    person_hmac TEXT NOT NULL,
    person_first_seen TEXT NOT NULL,
    campaign_id TEXT,
    creative_id TEXT
);

CREATE TABLE IF NOT EXISTS qualifications (
    qual_id TEXT PRIMARY KEY,
    lead_id TEXT NOT NULL REFERENCES leads(lead_id),
    qualified_at TEXT NOT NULL,
    segment_code TEXT,
    is_qualified INTEGER NOT NULL CHECK (is_qualified IN (0, 1))
);

CREATE TABLE IF NOT EXISTS deals (
    deal_id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    person_hmac TEXT NOT NULL,
    person_first_seen TEXT NOT NULL,
    campaign_id TEXT,
    creative_id TEXT,
    stage TEXT NOT NULL,
    deal_amount_gross REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    invoice_id TEXT NOT NULL,
    tx_type TEXT NOT NULL CHECK (tx_type IN ('payment_settled', 'refund_settled')),
    paid_at TEXT NOT NULL,
    person_hmac TEXT NOT NULL,
    person_first_seen TEXT NOT NULL,
    campaign_id TEXT,
    creative_id TEXT,
    amount_gross REAL NOT NULL,
    PRIMARY KEY (invoice_id, tx_type)
);
