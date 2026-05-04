import re
import os
import random
import pandas as pd
from datetime import datetime

# =========================
# 1. KIỂM TRA DỮ LIỆU (VALIDATION)
# =========================

def is_empty(text: str) -> bool:
    """Kiểm tra chuỗi rỗng"""
    return not text or text.strip() == ""

def is_valid_name(name: str) -> bool:
    """Tên chỉ chứa chữ, số và khoảng trắng"""
    if is_empty(name):
        return False
    return bool(re.match(r"^[A-Za-z0-9\sÀ-ỹ]+$", name)) # Hỗ trợ thêm tiếng Việt cơ bản

# =========================
# 2. ĐỊNH DẠNG HIỂN THỊ (FORMATTING)
# =========================

def format_product_id(pid: int) -> str:
    return f"P{pid:04d}"

def format_percentage(value: float) -> str:
    return f"{value:.2f}%"

def current_timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# =========================
# 3. THỐNG KÊ (STATISTICS)
# =========================

def calculate_rates(results: list):
    """Tính toán nhanh % đạt và % lỗi"""
    if not results:
        return 0.0, 0.0
    
    total = len(results)
    # Hỗ trợ cả dict và object TestResult
    pass_count = sum(1 for r in results if (r["status"] if isinstance(r, dict) else r.status) == "PASS")
    
    pass_rate = (pass_count / total) * 100
    error_rate = 100 - pass_rate
    return pass_rate, error_rate

# =========================
# 4. XUẤT DỮ LIỆU (EXPORT) - TÍNH NĂNG MỚI
# =========================

def export_to_excel(data_list: list, folder="exports"):
    """
    Xuất danh sách kết quả ra file Excel chuyên nghiệp
    """
    try:
        if not data_list:
            return False, "Không có dữ liệu để xuất."

        # Tạo thư mục exports nếu chưa có
        if not os.path.exists(folder):
            os.makedirs(folder)

        # Chuyển đổi dữ liệu (tương thích cả Object và Dict)
        clean_data = []
        for item in data_list:
            if hasattr(item, 'to_dict'): # Nếu là Object từ models
                clean_data.append(item.to_dict())
            else:
                clean_data.append(item)

        df = pd.DataFrame(clean_data)

        # Đặt tên file theo thời gian
        filename = f"Report_QC_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        path = os.path.join(folder, filename)

        # Xuất file
        df.to_excel(path, index=False, engine='openpyxl')
        
        return True, path
    except Exception as e:
        return False, str(e)