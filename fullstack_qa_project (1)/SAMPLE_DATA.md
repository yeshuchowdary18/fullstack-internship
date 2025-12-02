To add sample data, run sqlite3 qa.db < schema.sql then insert sample rows.
-- Optional: insert a sample user and question
INSERT INTO users (username, password_hash) VALUES ('demo', 'replace_with_hash');
