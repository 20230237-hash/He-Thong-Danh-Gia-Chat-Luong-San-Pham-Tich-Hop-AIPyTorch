from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class TestResult:
    """
    Model lưu kết quả kiểm thử sản phẩm trong hệ thống QC AI
    """

    product_name: str
    batch: str
    score: int
    status: str

    # danh sách lỗi (AI detect)
    errors: List[str] = field(default_factory=list)

    # thời gian test
    tested_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    # optional: id nếu lưu database
    id: Optional[int] = None

    # =========================
    # BUSINESS METHODS
    # =========================

    def is_passed(self) -> bool:
        """Kiểm tra đạt hay không"""
        return self.status.upper() == "PASS"


    def is_failed(self) -> bool:
        """Kiểm tra fail"""
        return self.status.upper() == "FAIL"


    def error_count(self) -> int:
        """Số lỗi phát hiện"""
        return len(self.errors)


    def quality_level(self) -> str:
        """
        Phân loại chất lượng nâng cao
        """
        if self.score >= 80:
            return "EXCELLENT"
        elif self.score >= 70:
            return "GOOD"
        elif self.score >= 50:
            return "MEDIUM"
        else:
            return "LOW"


    # =========================
    # CONVERT METHODS
    # =========================

    def to_dict(self) -> dict:
        """Convert sang dict để lưu Store / DB"""
        return {
            "id": self.id,
            "product": self.product_name,
            "batch": self.batch,
            "score": self.score,
            "status": self.status,
            "errors": self.errors,
            "tested_at": self.tested_at
        }


    @staticmethod
    def from_dict(data: dict) -> "TestResult":
        """Convert từ dict về object"""
        return TestResult(
            id=data.get("id"),
            product_name=data.get("product"),
            batch=data.get("batch"),
            score=data.get("score"),
            status=data.get("status"),
            errors=data.get("errors", []),
            tested_at=data.get("tested_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )