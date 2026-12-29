INSERT OR IGNORE INTO members (member_id, full_name, email, joined_on) VALUES
(1, 'Ayesha Khan',   'ayesha@example.com', '2026-01-10'),
(2, 'Bilal Ahmed',   'bilal@example.com',  '2026-02-04'),
(3, 'Sara Malik',    'sara@example.com',   '2026-02-20');

INSERT OR IGNORE INTO books (book_id, title, author, category, total_copies) VALUES
(1, 'Database System Concepts', 'Silberschatz', 'CS',      4),
(2, 'Clean Code',               'Robert Martin','CS',      3),
(3, 'Atomic Habits',            'James Clear',  'Self',    5),
(4, 'Sapiens',                  'Yuval Harari', 'History', 2);

INSERT OR IGNORE INTO loans (loan_id, member_id, book_id, borrowed_on, due_on, returned_on) VALUES
(1, 1, 1, '2026-03-01', '2026-03-15', '2026-03-12'),
(2, 2, 2, '2026-03-05', '2026-03-19', NULL),
(3, 1, 3, '2026-03-10', '2026-03-24', NULL),
(4, 3, 4, '2026-03-12', '2026-03-26', '2026-03-20');