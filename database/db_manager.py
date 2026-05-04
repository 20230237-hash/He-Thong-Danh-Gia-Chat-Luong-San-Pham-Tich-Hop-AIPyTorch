import sqlite3
from typing import List, Any, Optional

from database import queries as q


class DBManager:
    """
    SQLite DB Manager cho QC_AI_SYSTEM
    - CRUD tập trung
    - an toàn null
    - ổn định cho SCADA mini
    - Đã tích hợp lưu ảnh sản phẩm
    - Đã tích hợp cấu hình trang About (Support Info)
    - Đã tích hợp Phân quyền người dùng (Users RBAC)
    """

    def __init__(self, db_name: str = "qc_ai.db"):
        self.db_name = db_name
        self.conn = sqlite3.connect(self.db_name, check_same_thread=False)
        self.cursor = self.conn.cursor()

        self.create_tables()

    # =========================
    # INIT TABLES
    # =========================
    def create_tables(self):
        self.cursor.execute(q.CREATE_PRODUCTS_TABLE)
        self.cursor.execute(q.CREATE_RESULTS_TABLE)
        
        # --- THÊM MỚI: Bảng Phân quyền người dùng ---
        self.cursor.execute(q.CREATE_USERS_TABLE)
        self.cursor.execute(q.INSERT_INITIAL_USERS)
        
        self.conn.commit()
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
        # Bảng lưu thông tin hỗ trợ (About Page)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS support_info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                app_name TEXT,
                version TEXT,
                developer TEXT,
                guide_text TEXT
            )
        ''')
        self.conn.commit()
        
        # Tự động chèn dữ liệu mẫu nếu bảng support_info đang trống
        self.init_default_support_info()

    def set_setting(self, key, value):
        """Lưu hoặc cập nhật một cài đặt"""
        self.cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
        self.conn.commit()

    def get_setting(self, key, default=None):
        """Đọc một cài đặt, nếu không có thì trả về giá trị mặc định"""
        self.cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = self.cursor.fetchone()
        return row[0] if row else default

    # =========================
    # CORE EXECUTION
    # =========================
    def execute(self, query: str, params: tuple = ()):
        self.cursor.execute(query, params)
        self.conn.commit()

    def fetch_all(self, query: str, params: tuple = ()) -> List[Any]:
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    def fetch_one(self, query: str, params: tuple = ()) -> Optional[Any]:
        self.cursor.execute(query, params)
        return self.cursor.fetchone()

    def delete_product(self, product_id: int):
        self.execute(q.DELETE_PRODUCT, (product_id,))

    def delete_result(self, result_id: int):
        self.execute(q.DELETE_RESULT, (result_id,))

    # =========================
    # PRODUCT
    # =========================
    def add_product(self, product: dict):
        self.execute(
            q.INSERT_PRODUCT,
            (
                product.get("name", ""),
                product.get("type", ""),
                product.get("batch", ""),
                product.get("image_path", ""),
                product.get("created_at", ""),
                product.get("status", "")
            )
        )

    def get_all_products(self):
        return self.fetch_all(q.SELECT_ALL_PRODUCTS)

    def delete_all_products(self):
        self.execute(q.DELETE_ALL_PRODUCTS)

    # =========================
    # RESULTS (HISTORY)
    # =========================
    def add_result(self, result: dict):
        self.execute(
            q.INSERT_RESULT,
            (
                result.get("product", ""),
                result.get("batch", ""),
                result.get("score", 0),
                result.get("status", ""),
                str(result.get("errors", [])),
                result.get("image_path", ""),
                result.get("tested_at", "")
            )
        )

    def get_all_results(self):
        return self.fetch_all(q.SELECT_ALL_RESULTS)

    def delete_all_results(self):
        self.execute(q.DELETE_ALL_RESULTS)

    # =========================
    # SAFE STATISTICS (FIX CRASH)
    # =========================
    def _safe_fetch_one(self, query):
        result = self.fetch_one(query)
        return result[0] if result and result[0] is not None else 0

    def get_count_products(self):
        return self._safe_fetch_one(q.COUNT_PRODUCTS)

    def get_count_results(self):
        return self._safe_fetch_one(q.COUNT_RESULTS)

    def get_pass_count(self):
        return self._safe_fetch_one(q.COUNT_PASS)

    def get_fail_count(self):
        return self._safe_fetch_one(q.COUNT_FAIL)

    def get_avg_score(self):
        return self._safe_fetch_one(q.AVG_SCORE)

    def get_max_score(self):
        return self._safe_fetch_one(q.MAX_SCORE)

    def get_min_score(self):
        return self._safe_fetch_one(q.MIN_SCORE)

    # =========================
    # BATCH ANALYSIS (FIX ZERO DIVISION)
    # =========================
    def get_batch_analysis(self):
        rows = self.fetch_all(q.BATCH_ANALYSIS)
        result = []

        for batch, total, pass_count in rows:
            total = total or 0
            pass_count = pass_count or 0

            fail = total - pass_count
            rate = (pass_count / total * 100) if total > 0 else 0

            result.append({
                "batch": batch,
                "total": total,
                "pass": pass_count,
                "fail": fail,
                "pass_rate": round(rate, 2)
            })

        return result

    # =========================
    # SUPPORT INFO (ABOUT PAGE)
    # =========================
    def init_default_support_info(self):
        """Kiểm tra và tạo dữ liệu mặc định cho trang About nếu chưa có"""
        count = self._safe_fetch_one("SELECT COUNT(*) FROM support_info")
        if count == 0:
            default_guide = (
                "1. Tab 'Khai báo | Quét': Cập nhật sản phẩm & bắt đầu nhận diện.\n"
                "2. Tab 'Nhật ký QC': Xem lịch sử và xuất file Excel.\n"
                "3. Tab 'Tổng quan Kho': Kiểm tra số lượng tồn kho.\n"
                "4. Tab 'Cài đặt Hệ thống': Điều chỉnh thông số AI."
            )
            self.execute('''
                INSERT INTO support_info (app_name, version, developer, guide_text)
                VALUES (?, ?, ?, ?)
            ''', ("HỆ THỐNG SCADA PRO - AI VISION", "1.0.0", "SCADA Team", default_guide))

    def get_support_info(self) -> dict:
        """Đọc thông tin hỗ trợ mới nhất để hiển thị lên UI"""
        row = self.fetch_one("SELECT app_name, version, developer, guide_text FROM support_info ORDER BY id DESC LIMIT 1")
        if row:
            return {
                "app_name": row[0],
                "version": row[1],
                "developer": row[2],
                "guide_text": row[3]
            }
        return {
            "app_name": "Lỗi CSDL",
            "version": "N/A",
            "developer": "N/A",
            "guide_text": "Không thể tải hướng dẫn từ Database."
        }

    def update_support_info(self, app_name: str, version: str, developer: str, guide_text: str):
        """Xóa cái cũ và lưu nội dung mới (Dành cho chức năng chỉnh sửa sau này)"""
        self.execute("DELETE FROM support_info") # Xóa dòng cũ để tránh bị rác DB
        self.execute('''
            INSERT INTO support_info (app_name, version, developer, guide_text)
            VALUES (?, ?, ?, ?)
        ''', (app_name, version, developer, guide_text))

    # =========================
    # USERS & AUTHENTICATION
    # =========================
    def verify_login(self, username: str, password: str) -> Optional[str]:
        """
        Kiểm tra đăng nhập. 
        Trả về 'Admin' hoặc 'Operator' nếu đúng.
        Trả về None nếu sai tài khoản/mật khẩu.
        """
        self.cursor.execute(q.VERIFY_LOGIN, (username, password))
        row = self.cursor.fetchone()
        return row[0] if row else None

    # =========================
    # CLOSE
    # =========================
    def close(self):
        self.conn.close()