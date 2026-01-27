-- Database Schema for Helivelton's FastAPI
-- PostgreSQL

-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user',            -- 'user' or 'admin'
    is_active BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);

-- Index for faster email lookups
CREATE UNIQUE INDEX ix_users_email ON users (email);

-- Request logs table (API audit trail)
CREATE TABLE request_logs (
    id SERIAL PRIMARY KEY,
    method VARCHAR(10) NOT NULL,
    path VARCHAR(500) NOT NULL,
    status_code INTEGER NOT NULL,
    client_ip VARCHAR(45),
    user_agent VARCHAR(500),
    user_id INTEGER,
    duration_ms INTEGER,
    request_body TEXT,                                    -- Sensitive fields are redacted
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
);
