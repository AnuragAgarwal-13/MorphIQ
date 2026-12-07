BEGIN;

-- 1. Financial transactions

CREATE TABLE IF NOT EXISTS transactions (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    customer_name VARCHAR(100) NOT NULL,

    amount NUMERIC(12, 2) NOT NULL
        CHECK (amount > 0),

    status VARCHAR(20) NOT NULL
        CHECK (status IN ('SUCCESS', 'FAILED', 'PENDING')),

    payment_method VARCHAR(30) NOT NULL,

    error_code VARCHAR(50),

    risk_score NUMERIC(5, 2) NOT NULL DEFAULT 0
        CHECK (risk_score BETWEEN 0 AND 100),

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 2. User preferences

CREATE TABLE IF NOT EXISTS user_preferences (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    user_key VARCHAR(100) UNIQUE NOT NULL,

    preferred_density VARCHAR(20) NOT NULL DEFAULT 'comfortable'
        CHECK (preferred_density IN ('compact', 'comfortable')),

    font_scale NUMERIC(3, 2) NOT NULL DEFAULT 1.00
        CHECK (font_scale BETWEEN 1.00 AND 2.00),

    component_weights JSONB NOT NULL DEFAULT '{}'::jsonb,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 3. Intent prediction history

CREATE TABLE IF NOT EXISTS intent_history (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    user_key VARCHAR(100) NOT NULL
        REFERENCES user_preferences(user_key),

    input_text TEXT NOT NULL,

    predicted_intent VARCHAR(50) NOT NULL,

    confidence DOUBLE PRECISION NOT NULL
        CHECK (confidence BETWEEN 0 AND 1),

    device_type VARCHAR(20) NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 4. Layout feedback

CREATE TABLE IF NOT EXISTS layout_feedback (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    intent_history_id BIGINT NOT NULL
        REFERENCES intent_history(id) ON DELETE CASCADE,

    component_id VARCHAR(100) NOT NULL,

    feedback_type VARCHAR(20) NOT NULL
        CHECK (feedback_type IN (
            'LIKE', 'DISLIKE', 'PIN', 'HIDE'
        )),

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- Database indexes

CREATE INDEX IF NOT EXISTS idx_transactions_status_date
ON transactions(status, created_at);

CREATE INDEX IF NOT EXISTS idx_transactions_created_at
ON transactions(created_at);

CREATE INDEX IF NOT EXISTS idx_intent_history_user
ON intent_history(user_key, created_at);

CREATE INDEX IF NOT EXISTS idx_feedback_intent
ON layout_feedback(intent_history_id);


COMMIT;