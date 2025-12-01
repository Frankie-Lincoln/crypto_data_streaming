-- bigquery_schema.sql
-- DDL statement to create the BigQuery table for real-time crypto trades.
-- This table is designed for high-volume streaming inserts and analytics.

CREATE TABLE IF NOT EXISTS `crypto_analysis.trades` (
    -- The timestamp of the trade event from the exchange (Binance 'E' field).
    event_time TIMESTAMP NOT NULL,

    -- The trading pair symbol (e.g., 'BTCUSDT', 'ETHUSDT').
    symbol STRING NOT NULL,

    -- The price of the trade. NUMERIC is used for exact decimal precision 
    -- to prevent floating-point inaccuracies common with FLOAT64 in financial data.
    price NUMERIC NOT NULL,

    -- The quantity/volume of the trade. NUMERIC ensures exactness for totals.
    quantity NUMERIC NOT NULL,

    -- The source exchange for enrichment.
    exchange STRING NOT NULL
)
PARTITION BY DATE(event_time)
CLUSTER BY symbol, event_time
OPTIONS(
    -- Set the table description
    description = 'Real-time aggregated trade data streamed from the Binance WebSocket via Pub/Sub.',
    
    -- Specify the partitioning strategy for query performance and cost
    -- Use ingestion time partitioning if event_time isn't reliable, but 
    -- event_time is the correct analytical column here.
    partition_expiration_days = NULL -- Set a value here (e.g., 90) to manage data retention
);