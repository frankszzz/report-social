-- Enable TimescaleDB extension
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- Dimensions
CREATE TABLE dim_campaigns (
    campaign_id VARCHAR(255) PRIMARY KEY,
    platform VARCHAR(50) NOT NULL, -- 'google', 'meta', 'tiktok'
    campaign_name VARCHAR(255),
    account_id VARCHAR(255),
    account_name VARCHAR(255),
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dim_adsets (
    adset_id VARCHAR(255) PRIMARY KEY,
    campaign_id VARCHAR(255) REFERENCES dim_campaigns(campaign_id),
    platform VARCHAR(50) NOT NULL,
    adset_name VARCHAR(255),
    status VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dim_ads (
    ad_id VARCHAR(255) PRIMARY KEY,
    adset_id VARCHAR(255) REFERENCES dim_adsets(adset_id),
    campaign_id VARCHAR(255) REFERENCES dim_campaigns(campaign_id),
    platform VARCHAR(50) NOT NULL,
    ad_name VARCHAR(255),
    status VARCHAR(50),
    creative_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Fact Table: Daily Metrics (Hypertable)
CREATE TABLE fact_daily_metrics (
    date DATE NOT NULL,
    platform VARCHAR(50) NOT NULL,
    campaign_id VARCHAR(255) REFERENCES dim_campaigns(campaign_id),
    adset_id VARCHAR(255) REFERENCES dim_adsets(adset_id),
    ad_id VARCHAR(255) REFERENCES dim_ads(ad_id),
    
    -- Traffic
    impressions BIGINT DEFAULT 0,
    clicks BIGINT DEFAULT 0,
    spend DECIMAL(10, 2) DEFAULT 0.0,
    
    -- Conversion (Platform reported)
    conversions BIGINT DEFAULT 0,
    conversion_value DECIMAL(10, 2) DEFAULT 0.0,
    
    -- GA4 / Store Data (Attributed)
    sessions BIGINT DEFAULT 0,
    add_to_cart BIGINT DEFAULT 0,
    checkouts BIGINT DEFAULT 0,
    purchases BIGINT DEFAULT 0,
    revenue DECIMAL(10, 2) DEFAULT 0.0,
    orders BIGINT DEFAULT 0,
    
    -- Calculated (Materialized views can be used, but storing for simplicity if pre-calc)
    -- Storing raw mostly, calculated fields in views
    
    currency VARCHAR(10) DEFAULT 'PEN',
    
    UNIQUE (date, platform, ad_id) -- Ensure unique daily record per ad
);

-- Convert to Hypertable
SELECT create_hypertable('fact_daily_metrics', 'date');

-- Indexes are defined in indexes.sql
