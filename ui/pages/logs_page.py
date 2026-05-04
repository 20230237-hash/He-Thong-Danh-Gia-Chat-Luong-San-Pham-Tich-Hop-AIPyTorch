from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                               QTableWidget, QHeaderView, QAbstractItemView, QTableWidgetItem, QMessageBox)
from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QColor, QFont
from core.store import Store 
import pandas as pd
from PySide6.QtWidgets import QFileDialog

class LogsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        Store.subscribe(self.refresh_data)

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        header_layout = QHBoxLayout()
        
        lbl_title = QLabel("NHẬT KÝ KIỂM ĐỊNH (QC LOGS)")
        lbl_title.setObjectName("PageTitle")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: bold;")
        
        # --- ĐÃ SỬA: Nút XÓA DÒNG CHỌN ---
        self.btn_clear_logs = QPushButton("🗑️ XÓA DÒNG CHỌN")
        self.btn_clear_logs.setFixedWidth(160)
        self.btn_clear_logs.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_clear_logs.setStyleSheet("""
            QPushButton { background-color: #ef4444; color: white; border: none; padding: 10px; font-weight: bold; border-radius: 8px; }
            QPushButton:hover { background-color: #dc2626; }
        """)
        self.btn_clear_logs.clicked.connect(self.confirm_clear_logs)

        self.btn_export = QPushButton("📊 XUẤT EXCEL")
        self.btn_export.setFixedWidth(180)
        self.btn_export.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_export.setStyleSheet("""
            QPushButton { background-color: #10b981; color: white; border: none; padding: 10px; font-weight: bold; border-radius: 8px; }
            QPushButton:hover { background-color: #059669; }
        """)
        self.btn_export.clicked.connect(self.export_excel)

        header_layout.addWidget(lbl_title)
        header_layout.addStretch() 
        header_layout.addWidget(self.btn_clear_logs)
        header_layout.addWidget(self.btn_export)
        layout.addLayout(header_layout)

        self.table_logs = QTableWidget()
        self.table_logs.setColumnCount(5)
        self.table_logs.setHorizontalHeaderLabels(["Sản phẩm", "Điểm AI", "Kết Quả", "Chi tiết lỗi", "Mã Lô"])
        self.table_logs.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.table_logs.setAlternatingRowColors(False) 
        
        self.table_logs.verticalHeader().setVisible(False)
        self.table_logs.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table_logs.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.table_logs)

    # --- ĐÃ SỬA: Hàm xóa dựa trên các dòng đang được click (bôi xanh) ---
    def confirm_clear_logs(self):
        selected_items = self.table_logs.selectedItems()
        if not selected_items:
            QMessageBox.warning(self, "Nhắc nhở", "Vui lòng click chọn ít nhất 1 dòng trên bảng để xóa!")
            return
            
        # Lọc ra danh sách các dòng (row) đang chọn (tránh bị trùng lặp do 1 dòng có nhiều cột)
        selected_rows = set(item.row() for item in selected_items)
        
        # Lấy ID ẩn trong cột 0 của các dòng đó
        ids_to_delete = []
        for row in selected_rows:
            r_id = self.table_logs.item(row, 0).data(Qt.UserRole)
            if r_id:
                ids_to_delete.append(r_id)
                
        reply = QMessageBox.question(
            self, 
            "Xác nhận Xóa", 
            f"Bạn có chắc chắn muốn xóa {len(ids_to_delete)} kết quả đã chọn không?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            Store.remove_results(ids_to_delete)
            QMessageBox.information(self, "Thành công", f"Đã xóa {len(ids_to_delete)} kết quả!")

    def refresh_data(self):
        results = Store.get_results()
        self.table_logs.setRowCount(len(results))
        for i, r in enumerate(reversed(results)):
            # --- ĐÃ SỬA: Giấu ID vào Data của ô Sản phẩm ---
            item_prod = QTableWidgetItem(str(r.get("product", "")))
            item_prod.setData(Qt.UserRole, r.get("id")) 
            self.table_logs.setItem(i, 0, item_prod)
            
            score_item = QTableWidgetItem(f"{r.get('score', 0)} / 100")
            score_item.setTextAlignment(Qt.AlignCenter)
            self.table_logs.setItem(i, 1, score_item)
            
            status = r.get("status", "FAIL")
            res_item = QTableWidgetItem(status)
            res_item.setTextAlignment(Qt.AlignCenter)
            res_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
            if status == "PASS": res_item.setForeground(QColor("#10b981"))
            elif status == "WARNING": res_item.setForeground(QColor("#f59e0b"))
            else: res_item.setForeground(QColor("#ef4444"))
            self.table_logs.setItem(i, 2, res_item)
            
            self.table_logs.setItem(i, 3, QTableWidgetItem(str(r.get("reason", "Đạt chuẩn"))))
            self.table_logs.setItem(i, 4, QTableWidgetItem(str(r.get("batch", "N/A"))))

    def export_excel(self):
        results = Store.get_results()
        
        if not results:
            QMessageBox.warning(self, "Cảnh báo", "Không có dữ liệu trong Nhật ký để xuất!")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, 
            "Lưu file Excel", 
            "Nhat_Ky_QC.xlsx",
            "Excel Files (*.xlsx);;All Files (*)"
        )

        if file_path:
            try:
                df = pd.DataFrame(results)
                
                df.rename(columns={
                    'product': 'Sản phẩm',
                    'score': 'Điểm AI',
                    'status': 'Kết Quả',
                    'reason': 'Chi tiết lỗi',
                    'batch': 'Mã Lô'
                }, inplace=True)

                # Loại bỏ cột 'id' ẩn (nếu có) trước khi xuất Excel cho đẹp
                if 'id' in df.columns:
                    df.drop(columns=['id'], inplace=True)

                df.to_excel(file_path, index=False)
                QMessageBox.information(self, "Thành công", f"Đã lưu dữ liệu ra file Excel thành công!\n\nĐường dẫn: {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "Lỗi", f"Không thể xuất file Excel.\nLỗi chi tiết: {str(e)}")