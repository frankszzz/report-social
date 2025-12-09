-- Indexes for Drill-down performance
CREATE INDEX idx_fact_daily_metrics_campaign ON fact_daily_metrics (campaign_id, date DESC);
CREATE INDEX idx_fact_daily_metrics_adset ON fact_daily_metrics (adset_id, date DESC);
CREATE INDEX idx_fact_daily_metrics_platform ON fact_daily_metrics (platform, date DESC);

-- Composite indexes for common queries
CREATE INDEX idx_fact_daily_metrics_comp_camp ON fact_daily_metrics (campaign_id, date, platform);
CREATE INDEX idx_fact_daily_metrics_comp_adset ON fact_daily_metrics (adset_id, date, platform);

-- Indexes on Dimensions for search/filtering
CREATE INDEX idx_dim_campaigns_name ON dim_campaigns (campaign_name);
CREATE INDEX idx_dim_adsets_name ON dim_adsets (adset_name);
CREATE INDEX idx_dim_ads_name ON dim_ads (ad_name);
