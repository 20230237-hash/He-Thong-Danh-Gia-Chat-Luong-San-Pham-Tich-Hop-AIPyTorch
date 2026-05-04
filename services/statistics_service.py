from collections import defaultdict


class StatisticsService:
    """
    Service xử lý thống kê cho hệ thống QC AI
    Không phụ thuộc UI → đúng kiến trúc Service Layer
    """

    # =========================
    # BASIC STATISTICS
    # =========================

    @staticmethod
    def total_products(results: list) -> int:
        return len(results)


    @staticmethod
    def count_pass(results: list) -> int:
        return sum(1 for r in results if r["status"] == "PASS")


    @staticmethod
    def count_fail(results: list) -> int:
        return sum(1 for r in results if r["status"] == "FAIL")


    @staticmethod
    def pass_rate(results: list) -> float:
        if not results:
            return 0.0
        return (StatisticsService.count_pass(results) / len(results)) * 100


    @staticmethod
    def fail_rate(results: list) -> float:
        if not results:
            return 0.0
        return (StatisticsService.count_fail(results) / len(results)) * 100


    # =========================
    # AI SCORE ANALYSIS
    # =========================

    @staticmethod
    def average_score(results: list) -> float:
        if not results:
            return 0.0

        total_score = sum(r.get("score", 0) for r in results)
        return total_score / len(results)


    @staticmethod
    def max_score(results: list) -> int:
        if not results:
            return 0
        return max(r.get("score", 0) for r in results)


    @staticmethod
    def min_score(results: list) -> int:
        if not results:
            return 0
        return min(r.get("score", 0) for r in results)


    # =========================
    # BATCH ANALYSIS
    # =========================

    @staticmethod
    def analyze_by_batch(results: list) -> dict:
        """
        Phân tích theo batch:
        - số lượng
        - pass rate
        """

        batch_data = defaultdict(list)

        for r in results:
            batch = r.get("batch", "UNKNOWN")
            batch_data[batch].append(r)

        report = {}

        for batch, items in batch_data.items():
            total = len(items)
            passed = sum(1 for i in items if i["status"] == "PASS")

            report[batch] = {
                "total": total,
                "pass": passed,
                "fail": total - passed,
                "pass_rate": (passed / total * 100) if total else 0
            }

        return report


    # =========================
    # SUMMARY REPORT
    # =========================

    @staticmethod
    def generate_summary(results: list) -> dict:
        """
        Báo cáo tổng hợp toàn hệ thống QC AI
        """

        return {
            "total_products": StatisticsService.total_products(results),
            "pass_count": StatisticsService.count_pass(results),
            "fail_count": StatisticsService.count_fail(results),
            "pass_rate": round(StatisticsService.pass_rate(results), 2),
            "fail_rate": round(StatisticsService.fail_rate(results), 2),
            "avg_score": round(StatisticsService.average_score(results), 2),
            "max_score": StatisticsService.max_score(results),
            "min_score": StatisticsService.min_score(results),
        }