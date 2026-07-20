-- =============================================================
-- Sample seed data (reference only)
-- =============================================================
-- The Flask app seeds the database automatically and much more
-- thoroughly via seed_data.py (which also hashes passwords
-- correctly using Werkzeug). This file is a minimal illustrative
-- reference for manually inspecting/seeding the schema with a
-- SQLite client if you are not running app.py.
-- =============================================================

INSERT INTO questions (category, topic, difficulty, question, ideal_keywords) VALUES
('HR', 'Introduction', 'Easy', 'Tell me about yourself.', 'background,skills,experience,goals'),
('Technical', 'Data Structures', 'Easy', 'What is the difference between a stack and a queue?', 'stack,queue,lifo,fifo'),
('Aptitude', 'Percentages', 'Easy', 'What is 15% of 240?', 'percentage,calculation,fraction');

INSERT INTO coding_questions (title, description, sample_input, sample_output, difficulty, starter_code) VALUES
('Sum of Two Numbers', 'Read two integers and print their sum.', '3 5', '8', 'Easy',
 'a, b = map(int, input().split())');

-- NOTE: user passwords must be Werkzeug password hashes, not plaintext.
-- Use seed_data.py (python seed_data.py) to create demo accounts correctly.
