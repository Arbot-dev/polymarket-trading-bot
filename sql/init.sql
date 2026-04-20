-- Polymarket Trading Bot Database Schema

CREATE TABLE IF NOT EXISTS markets (
    market_id VARCHAR(255) PRIMARY KEY,
    condition_id VARCHAR(255) NOT NULL,
    question TEXT,
    ticker VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS orders (
    order_id VARCHAR(255) PRIMARY KEY,
    market_id VARCHAR(255) REFERENCES markets(market_id),
    side VARCHAR(10) CHECK (side IN ('BUY', 'SELL')),
    price DECIMAL(18, 8) NOT NULL,
    amount DECIMAL(18, 8) NOT NULL,
    status VARCHAR(20) CHECK (status IN ('OPEN', 'FILLED', 'CANCELLED', 'PARTIALLY_FILLED')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS trades (
    trade_id VARCHAR(255) PRIMARY KEY,
    order_id VARCHAR(255) REFERENCES orders(order_id),
    market_id VARCHAR(255) REFERENCES markets(market_id),
    price DECIMAL(18, 8) NOT NULL,
    amount DECIMAL(18, 8) NOT NULL,
    executed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS positions (
    market_id VARCHAR(255) PRIMARY KEY REFERENCES markets(market_id),
    amount DECIMAL(18, 8) DEFAULT 0,
    average_entry DECIMAL(18, 8) DEFAULT 0,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS pnl_history (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    total_equity DECIMAL(18, 8) NOT NULL,
    unrealized_pnl DECIMAL(18, 8) NOT NULL,
    realized_pnl DECIMAL(18, 8) NOT NULL
);
