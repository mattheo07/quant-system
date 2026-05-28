CREATE TABLE IF NOT EXISTS daily_bars (
    ticker          VARCHAR(10) NOT NULL,
    date            DATE NOT NULL,
    open            DOUBLE PRECISION,
    high            DOUBLE PRECISION,
    low             DOUBLE PRECISION,
    close           DOUBLE PRECISION,
    adjusted_close  DOUBLE PRECISION,
    volume          BIGINT,
    PRIMARY KEY (ticker, date)
);

CREATE INDEX IF NOT EXISTS idx_daily_bars_date ON daily_bars (date);