from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTableWidget, QHeaderView, QAbstractItemView, QTableWidgetItem
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from core.store import Store

class InventoryPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        Store.subscribe(self.refresh_data) # Tự động cập nhật

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        lbl_title = QLabel("TỔNG QUAN KHO HÀNG")
        
        layout.addWidget(lbl_title)

        self.table_inv = QTableWidget()
        self.table_inv.setColumnCount(4)
        self.table_inv.setHorizontalHeaderLabels(["Mã Lô", "Tổng số lượng", "Đạt (PASS)", "Lỗi (FAIL)"])
        self.table_inv.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table_inv.setAlternatingRowColors(True)
        self.table_inv.verticalHeader().setVisible(False)
        self.table_inv.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table_inv.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.table_inv)

    def refresh_data(self):
        results = Store.get_results()
        batch_stats = {}
        for r in results:
            b = str(r.get("batch", "N/A"))
            if b not in batch_stats: batch_stats[b] = {"total": 0, "pass": 0, "fail": 0}
            batch_stats[b]["total"] += 1
            if r.get("status") == "PASS": batch_stats[b]["pass"] += 1
            else: batch_stats[b]["fail"] += 1
        
        self.table_inv.setRowCount(len(batch_stats))
        for i, (b_name, stat) in enumerate(batch_stats.items()):
            self.table_inv.setItem(i, 0, QTableWidgetItem(b_name))
            
            total_item = QTableWidgetItem(str(stat["total"]))
            total_item.setTextAlignment(Qt.AlignCenter)
            self.table_inv.setItem(i, 1, total_item)

            pass_item = QTableWidgetItem(str(stat["pass"]))
            pass_item.setTextAlignment(Qt.AlignCenter)
            pass_item.setForeground(QColor("#10b981")); pass_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
            self.table_inv.setItem(i, 2, pass_item)
            
            fail_item = QTableWidgetItem(str(stat["fail"]))
            fail_item.setTextAlignment(Qt.AlignCenter)
            fail_item.setForeground(QColor("#ef4444")); fail_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
            self.table_inv.setItem(i, 3, fail_item)