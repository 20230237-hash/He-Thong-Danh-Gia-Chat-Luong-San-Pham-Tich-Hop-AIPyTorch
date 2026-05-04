from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Product:
    """
    Model sản phẩm trong hệ thống QC_AI_SYSTEM
    """

    id: int
    name: str
    type: str

    # mã lô sản xuất
    batch: str = "UNKNOWN"

    # thời gian tạo sản phẩm
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    # trạng thái QC (optional, cập nhật sau khi test)
    status: Optional[str] = None

    # =========================
    # BUSINESS METHODS
    # =========================

    def is_valid(self) -> bool:
        """
        Kiểm tra sản phẩm hợp lệ
        """
        return bool(self.name and self.name.strip())


    def mark_pass(self):
        """Đánh dấu đạt QC"""
        self.status = "PASS"


    def mark_fail(self):
        """Đánh dấu không đạt QC"""
        self.status = "FAIL"


    def is_passed(self) -> bool:
        return self.status == "PASS"


    def is_failed(self) -> bool:
        return self.status == "FAIL"


    # =========================
    # CONVERSION METHODS
    # =========================

    def to_dict(self) -> dict:
        """
        Convert sang dict để dùng với Store / DB / AI
        """
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "batch": self.batch,
            "created_at": self.created_at,
            "status": self.status
        }


    @staticmethod
    def from_dict(data: dict) -> "Product":
        """
        Convert từ dict → Product object
        """
        return Product(
            id=data.get("id", 0),
            name=data.get("name", ""),
            type=data.get("type", ""),
            batch=data.get("batch", "UNKNOWN"),
            created_at=data.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            status=data.get("status")
        )