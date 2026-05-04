from core.store import Store
from models.product import Product
from services.ai_checker import AIQualityChecker
from database.db_manager import DBManager


class ProductController:
    """
    Controller xử lý toàn bộ logic liên quan đến Product
    - UI gọi Controller
    - Controller gọi AI + DB + Store
    """

    def __init__(self):
        self.db = DBManager()

    # =========================
    # ADD PRODUCT
    # =========================

    def add_product(self, name: str, product_type: str, batch: str = None):
        """
        Thêm sản phẩm từ UI
        """

        product = Product(
            id=len(Store.products) + 1,
            name=name,
            type=product_type,
            batch=batch or f"BATCH-{len(Store.products) + 1}"
        )

        # lưu vào RAM (Store)
        Store.products.append(product.to_dict())

        # lưu vào DB
        self.db.add_product(product.to_dict())

        return product

    # =========================
    # GET PRODUCTS
    # =========================

    def get_all_products(self):
        """
        Lấy danh sách sản phẩm
        """

        data = self.db.get_all_products()

        # sync lại Store
        Store.products = [
            Product.from_dict({
                "id": r[0],
                "name": r[1],
                "type": r[2],
                "batch": r[3],
                "created_at": r[4],
                "status": r[5]
            }).to_dict()
            for r in data
        ]

        return Store.products

    # =========================
    # DELETE ALL
    # =========================

    def clear_products(self):
        """
        Xóa toàn bộ sản phẩm
        """

        Store.products.clear()
        self.db.delete_all_products()

    # =========================
    # RUN AI TEST ON PRODUCT
    # =========================

    def run_ai_check(self, product: dict):
        """
        Gọi AI checker cho 1 sản phẩm
        """

        result = AIQualityChecker.analyze(product)

        # lưu kết quả vào Store
        Store.results.append(result)

        # lưu DB
        self.db.add_result(result)

        return result

    # =========================
    # RUN FULL PRODUCTION LINE
    # =========================

    def run_full_test(self):
        """
        Chạy kiểm thử toàn bộ sản phẩm (giống dây chuyền nhà máy)
        """

        Store.results.clear()

        results = []

        for product in Store.products:
            result = AIQualityChecker.analyze(product)

            results.append(result)
            Store.results.append(result)

            # lưu DB
            self.db.add_result(result)

        return results

    # =========================
    # STATISTICS SHORTCUT
    # =========================

    def get_summary(self):
        """
        Lấy nhanh thống kê từ DB
        """

        return {
            "total_products": self.db.get_count_products(),
            "total_results": self.db.get_count_results(),
            "pass": self.db.get_pass_count(),
            "fail": self.db.get_fail_count(),
            "avg_score": self.db.get_avg_score(),
            "max_score": self.db.get_max_score(),
            "min_score": self.db.get_min_score(),
        }