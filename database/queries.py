# =========================
# QUERIES FOR PRODUCTS
# =========================
CREATE_PRODUCTS_TABLE = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    type TEXT,
    batch TEXT,
    image_path TEXT,     -- Thêm cột lưu đường dẫn ảnh
    created_at TEXT,
    status TEXT
)
"""

INSERT_PRODUCT = """
INSERT INTO products (name, type, batch, image_path, created_at, status)
VALUES (?, ?, ?, ?, ?, ?)
"""

SELECT_ALL_PRODUCTS = "SELECT * FROM products ORDER BY id DESC"
DELETE_ALL_PRODUCTS = "DELETE FROM products"
COUNT_PRODUCTS = "SELECT COUNT(id) FROM products"
DELETE_PRODUCT = "DELETE FROM products WHERE id = ?"

# =========================
# QUERIES FOR RESULTS (LỊCH SỬ)
# =========================
CREATE_RESULTS_TABLE = """
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product TEXT,
    batch TEXT,
    score INTEGER,
    status TEXT,
    errors TEXT,
    image_path TEXT,     -- Thêm cột lưu đường dẫn ảnh AI đã quét
    tested_at TEXT
)
"""

INSERT_RESULT = """
INSERT INTO results (product, batch, score, status, errors, image_path, tested_at)
VALUES (?, ?, ?, ?, ?, ?, ?)
"""

SELECT_ALL_RESULTS = "SELECT * FROM results ORDER BY id DESC"
DELETE_ALL_RESULTS = "DELETE FROM results"
DELETE_RESULT = "DELETE FROM results WHERE id = ?"

COUNT_RESULTS = "SELECT COUNT(id) FROM results"
COUNT_PASS = "SELECT COUNT(id) FROM results WHERE status = 'PASS'"
COUNT_FAIL = "SELECT COUNT(id) FROM results WHERE status IN ('FAIL', 'WARNING')"
AVG_SCORE = "SELECT AVG(score) FROM results"
MAX_SCORE = "SELECT MAX(score) FROM results"
MIN_SCORE = "SELECT MIN(score) FROM results"

BATCH_ANALYSIS = """
SELECT 
    batch, 
    COUNT(id) as total, 
    SUM(CASE WHEN status = 'PASS' THEN 1 ELSE 0 END) as pass_count
FROM results 
GROUP BY batch
"""

# =========================
# QUERIES FOR USERS (PHÂN QUYỀN) - MỚI THÊM
# =========================
CREATE_USERS_TABLE = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
"""

INSERT_INITIAL_USERS = """
INSERT OR IGNORE INTO users (username, password, role) VALUES 
('admin', '123456', 'Admin'),
('operator', '111111', 'Operator')
"""

VERIFY_LOGIN = "SELECT role FROM users WHERE username = ? AND password = ?"