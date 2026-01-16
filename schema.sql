-- Schema for pastquestion_hub (SQLite)
BEGIN TRANSACTION;

CREATE TABLE user (
    id INTEGER NOT NULL PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(120) NOT NULL,
    is_admin INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT (CURRENT_TIMESTAMP)
);

CREATE TABLE past_question (
    id INTEGER NOT NULL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    course_code VARCHAR(20) NOT NULL,
    course_name VARCHAR(200) NOT NULL,
    semester VARCHAR(20) NOT NULL,
    year INTEGER NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    uploaded_by INTEGER NOT NULL,
    uploaded_at DATETIME DEFAULT (CURRENT_TIMESTAMP),
    downloads INTEGER DEFAULT 0,
    FOREIGN KEY(uploaded_by) REFERENCES user(id)
);

-- Seed: default admin (password: admin123)
INSERT INTO user (username, email, password_hash, is_admin, created_at) VALUES (
    'admin',
    'admin@akatsi.edu.gh',
    'pbkdf2:sha256:600000$ZaSS3KYymDKsXjWF$146d28112230db8b672b4dcf0c47b431b83fc06890034d68819ab87f426444f2',
    1,
    CURRENT_TIMESTAMP
);

COMMIT;
