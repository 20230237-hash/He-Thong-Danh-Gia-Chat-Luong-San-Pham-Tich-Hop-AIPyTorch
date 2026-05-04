import random
from datetime import datetime


# =========================
# PRODUCT GENERATOR
# =========================

PRODUCT_TYPES = [
    "Snack",
    "Drink",
    "Candy",
    "Milk",
    "Biscuit",
    "Frozen Food",
    "Instant Food"
]


PRODUCT_NAMES = [
    "Alpha", "Beta", "Gamma", "Delta",
    "Omega", "Prime", "Nova", "Max",
    "Ultra", "Eco", "Fresh", "Pure"
]


def generate_product_name(index: int) -> str:
    """Tạo tên sản phẩm ngẫu nhiên có logic"""
    base = random.choice(PRODUCT_NAMES)
    return f"{base} Product {index}"


def generate_batch_code() -> str:
    """Tạo mã lô hàng"""
    return f"BATCH-{random.randint(1000, 9999)}"


def generate_products(n: int = 10) -> list:
    """
    Tạo danh sách sản phẩm giả lập
    dùng cho hệ thống QC AI
    """
    products = []

    for i in range(1, n + 1):
        products.append({
            "id": i,
            "name": generate_product_name(i),
            "type": random.choice(PRODUCT_TYPES),
            "batch": generate_batch_code(),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    return products


# =========================
# TEST RESULT GENERATOR (AI SIMULATION)
# =========================

def generate_test_result(product: dict) -> dict:
    """
    Tạo kết quả test giả lập cho 1 sản phẩm
    (dùng trong TestView)
    """

    # mô phỏng AI score
    score = random.randint(40, 100)

    # logic đánh giá
    status = "PASS" if score >= 70 else "FAIL"

    # số lỗi giả lập
    error_count = 0 if status == "PASS" else random.randint(1, 5)

    return {
        "product": product["name"],
        "batch": product.get("batch", "N/A"),
        "score": score,
        "status": status,
        "errors": error_count
    }


# =========================
# FULL PIPELINE GENERATOR
# =========================

def generate_full_qc_data(n: int = 10) -> dict:
    """
    Tạo toàn bộ pipeline:
    Product → Test Result
    """

    products = generate_products(n)
    results = []

    for p in products:
        results.append(generate_test_result(p))

    return {
        "products": products,
        "results": results
    }