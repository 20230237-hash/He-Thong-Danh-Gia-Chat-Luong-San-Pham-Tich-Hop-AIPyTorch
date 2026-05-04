import datetime
from threading import Lock

# --- FIX LỖI IMPORT Ở ĐÂY: DBManager (Viết hoa DB) ---
from database.db_manager import DBManager

# Khởi tạo Database Manager
db = DBManager()

class Store:
    """
    SCADA CENTRAL DATA HUB
    - thread-safe
    - realtime UI sync
    - checkbox selection stable
    - Tích hợp SQLite với DBManager
    - Tích hợp Persistent Settings (Lưu cài đặt vĩnh viễn)
    - Tích hợp Phân quyền RBAC (Role-Based Access Control)
    """

    # Quản lý trạng thái Chọn (Lưu ID thay vì Index)
    selected_ids = set() 
    
    subscribers = []
    lock = Lock()

    # =========================
    # SYSTEM SETTINGS (PERSISTENT & SESSION)
    # =========================
    # Biến phiên làm việc (Session - KHÔNG lưu xuống DB)
    is_logged_in = False
    current_role = None  # <-- THÊM MỚI: Lưu quyền 'Admin' hoặc 'Operator'
    
    # Cấu hình mặc định (sẽ được ghi đè bằng load_settings() bên dưới)
    camera_source = "upload"
    rtsp_url = ""
    ai_threshold = 80
    is_dark_mode = False

    @classmethod
    def load_settings(cls):
        """Hàm tự động gọi khi bật app để nạp cài đặt từ DB lên RAM"""
        with cls.lock:
            cls.camera_source = db.get_setting("camera_source", "upload")
            cls.rtsp_url = db.get_setting("rtsp_url", "")
            
            # Cố gắng ép kiểu về số nguyên cho ngưỡng AI
            try:
                cls.ai_threshold = int(db.get_setting("ai_threshold", 80))
            except:
                cls.ai_threshold = 80
                
            # Đảm bảo dark_mode được dịch đúng thành True/False
            db_dark = db.get_setting("is_dark_mode", "False")
            cls.is_dark_mode = True if str(db_dark).lower() == "true" else False

    @classmethod
    def update_config(cls, key, value):
        """Hàm gọi khi người dùng thay đổi cài đặt trên giao diện"""
        with cls.lock:
            # 1. Lưu vào RAM (để app xài ngay)
            setattr(cls, key, value)
            
            # 2. Lưu xuống DB (trừ trạng thái phiên đăng nhập vì tắt app là phải văng ra)
            if key not in ["is_logged_in", "current_role"]: # <-- FIX: Bỏ qua current_role
                db.set_setting(key, value)
        cls.notify()

    # =========================
    # SUBSCRIBE SYSTEM
    # =========================
    @classmethod
    def subscribe(cls, fn):
        if fn not in cls.subscribers:
            cls.subscribers.append(fn)

    @classmethod
    def notify(cls):
        for fn in list(cls.subscribers):
            try:
                fn()
            except Exception as e:
                print("Subscriber error:", e)

    # =========================
    # PRODUCT OPS
    # =========================
    @classmethod
    def add_product(cls, p: dict):
        with cls.lock:
            p = dict(p)
            p["created_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            p["status"] = "Active"
            db.add_product(p)  
        cls.notify()

    @classmethod
    def toggle_product(cls, index: int):
        with cls.lock:
            rows = db.get_all_products()
            if 0 <= index < len(rows):
                target_id = rows[index][0] 
                if target_id in cls.selected_ids:
                    cls.selected_ids.remove(target_id)
                else:
                    cls.selected_ids.add(target_id)
        cls.notify()

    @classmethod
    def set_products(cls, data: list):
        with cls.lock:
            db.delete_all_products()
            for p in data:
                p = dict(p)
                p["created_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                p["status"] = "Active"
                db.add_product(p)
        cls.notify()

    @classmethod
    def get_products(cls):
        with cls.lock:
            rows = db.get_all_products()
            products = []
            for row in rows:
                p_id = row[0]
                products.append({
                    "id": p_id,
                    "name": row[1],
                    "type": row[2],
                    "batch": row[3],
                    "image_path": row[4],
                    "created_at": row[5],
                    "status": row[6],
                    "selected": p_id in cls.selected_ids
                })
            return products

    @classmethod
    def get_selected_products(cls):
        return [p for p in cls.get_products() if p.get("selected")]

    @classmethod
    def remove_product(cls, p_id):
        with cls.lock:
            db.delete_product(p_id)
            if p_id in cls.selected_ids:
                cls.selected_ids.remove(p_id)
        cls.notify()

    @classmethod
    def remove_selected_products(cls):
        with cls.lock:
            for p_id in list(cls.selected_ids):
                db.delete_product(p_id)
            cls.selected_ids.clear() 
        cls.notify()

    # =========================
    # RESULT OPS
    # =========================
    @classmethod
    def add_result(cls, r: dict):
        with cls.lock:
            r = dict(r)
            r["tested_at"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            if "reason" in r and "errors" not in r:
                r["errors"] = r["reason"]
                
            db.add_result(r)
        cls.notify()

    @classmethod
    def clear_results(cls):
        with cls.lock:
            db.delete_all_results()
        cls.notify()

    @classmethod
    def remove_results(cls, result_ids: list):
        with cls.lock:
            for r_id in result_ids:
                db.delete_result(r_id)
        cls.notify()
        
    @classmethod
    def get_results(cls):
        with cls.lock:
            rows = db.get_all_results()
            results = []
            for row in rows:
                results.append({
                    "id": row[0],
                    "product": row[1],
                    "batch": row[2],
                    "score": row[3],
                    "status": row[4],
                    "reason": row[5], 
                    "image_path": row[6],
                    "timestamp": row[7]
                })
            return results

    # =========================
    # RESET
    # =========================
    @classmethod
    def reset(cls):
        with cls.lock:
            db.delete_all_products()
            db.delete_all_results()
            cls.selected_ids.clear()
        cls.notify()

    # =========================
    # DEBUG
    # =========================
    @classmethod
    def status(cls):
        with cls.lock:
            return {
                "products_in_db": db.get_count_products(),
                "results_in_db": db.get_count_results(),
                "pass_count": db.get_pass_count(),
                "fail_count": db.get_fail_count(),
                "selected_items": len(cls.selected_ids),
                "settings": {
                    "logged_in": cls.is_logged_in,
                    "role": cls.current_role,  # <-- THÊM MỚI: Theo dõi trạng thái quyền
                    "camera": cls.camera_source,
                    "ai_threshold": cls.ai_threshold,
                    "dark_mode": cls.is_dark_mode
                }
            }

# ==========================================
# KHỞI CHẠY TỰ ĐỘNG
# ==========================================
# Gọi hàm này 1 lần duy nhất ngay khi file được import 
# để kéo toàn bộ cài đặt từ CSDL lên RAM
Store.load_settings()