from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                               QPushButton, QTableWidget, QHeaderView, QAbstractItemView, 
                               QFileDialog, QMessageBox, QTableWidgetItem)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from core.store import Store

class InputPage(QWidget):
    def __init__(self, run_ai_callback):
        super().__init__()
        self.run_ai_callback = run_ai_callback
        self.image_path = ""
        self.setup_ui()
        Store.subscribe(self.refresh_table) # Lắng nghe Store để auto-update

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        lbl_title = QLabel("KHAI BÁO & KIỂM ĐỊNH")
        lbl_title.setObjectName("PageTitle")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: bold;")
        layout.addWidget(lbl_title)

        form_layout = QHBoxLayout()
        form_layout.setSpacing(15)
        self.name = QLineEdit(); self.name.setPlaceholderText("Tên sản phẩm (English)...")
        self.type = QLineEdit(); self.type.setPlaceholderText("Phân loại...")
        self.batch = QLineEdit(); self.batch.setPlaceholderText("Mã Lô (VD: B001)...")
        form_layout.addWidget(self.name); form_layout.addWidget(self.type); form_layout.addWidget(self.batch)
        
        self.lbl_img = QLabel("📷 Chưa chọn ảnh")
        self.lbl_img.setStyleSheet("font-style: italic; font-weight: 600;")
        
        btn_up = QPushButton("📁 Tải ảnh lên")
        btn_up.clicked.connect(self.upload_image)
        btn_up.setCursor(Qt.PointingHandCursor)
        
        # --- ĐÃ SỬA: Nút Xóa mục đã chọn ---
        btn_clear = QPushButton("🗑️ Xóa mục đã chọn")
        btn_clear.setStyleSheet("""
            QPushButton {
                background-color: transparent; 
                color: #ef4444; 
                border: 1px solid #ef4444;
                padding: 8px 15px; 
                border-radius: 6px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #fca5a5; color: black; }
        """)
        btn_clear.clicked.connect(self.delete_selected_product)
        btn_clear.setCursor(Qt.PointingHandCursor)

        btn_add = QPushButton("➕ Thêm vào Danh sách")
        btn_add.setObjectName("btnPrimary")
        btn_add.clicked.connect(self.add_product)
        btn_add.setCursor(Qt.PointingHandCursor)
        
        btn_run = QPushButton("🚀 BẮT ĐẦU KIỂM ĐỊNH AI")
        btn_run.setObjectName("btnRun")
        btn_run.clicked.connect(self.trigger_ai)
        btn_run.setCursor(Qt.PointingHandCursor)
        
        lay_action = QHBoxLayout()
        lay_action.setSpacing(15)
        lay_action.addWidget(btn_up); lay_action.addWidget(self.lbl_img, 1)
        lay_action.addWidget(btn_clear) 
        lay_action.addWidget(btn_add); lay_action.addWidget(btn_run)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Chọn", "Tên SP", "Loại", "Mã Lô", "Trạng thái Ảnh"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 60)
        
        self.table.setAlternatingRowColors(False) 
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.cellClicked.connect(self.handle_cell_click)
        
        layout.addLayout(form_layout)
        layout.addSpacing(10)
        layout.addLayout(lay_action)
        layout.addSpacing(15)
        layout.addWidget(self.table)

    # --- ĐÃ SỬA: Logic chỉ xóa mục đang được tick ---
    def delete_selected_product(self):
        selected_products = Store.get_selected_products()
        
        if not selected_products:
            QMessageBox.warning(self, "Nhắc nhở", "Vui lòng tick chọn (ô đầu tiên) sản phẩm cần xóa!")
            return
            
        # Lấy sản phẩm đang được tick
        target_product = selected_products[0]
        
        reply = QMessageBox.question(
            self, 
            "Xác nhận Xóa", 
            f"Bạn có chắc chắn muốn xóa sản phẩm:\n[{target_product.get('name')}] không?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # Lấy ID của sản phẩm để xóa trong DB
            p_id = target_product.get("id")
            if p_id:
                Store.remove_product(p_id) # Gọi hàm xóa trong Store
            else:
                QMessageBox.warning(self, "Lỗi", "Không thể xóa vì chưa có ID trong Database!")

    def upload_image(self):
        if Store.camera_source == "webcam":
            QMessageBox.warning(self, "Sai chế độ", "Hệ thống đang ở chế độ Webcam!\nVui lòng không cần tải ảnh lên, hệ thống sẽ tự chụp khi kiểm định.")
            return 
            
        elif Store.camera_source == "rtsp":
            QMessageBox.warning(self, "Sai chế độ", "Hệ thống đang kết nối Camera IP!\nVui lòng không cần tải ảnh lên, hệ thống sẽ tự lấy luồng trực tiếp.")
            return

        f, _ = QFileDialog.getOpenFileName(self, "Chọn Ảnh", "", "Images (*.png *.jpg *.jpeg)")
        if f: 
            self.image_path = f
            self.lbl_img.setText(f"✅ {f.split('/')[-1]}")
            self.lbl_img.setStyleSheet("color: #10b981; font-weight: bold;")

    def add_product(self):
        if Store.camera_source in ["webcam", "rtsp"]:
            self.image_path = "Luồng Camera Trực Tiếp"

        if not self.name.text() or not self.image_path: 
            QMessageBox.warning(self, "Thiếu thông tin", "Vui lòng nhập Tên sản phẩm và Tải ảnh (hoặc chọn dùng Camera ở Cài đặt)!")
            return
        
        p = {"name": self.name.text(), "type": self.type.text(), "batch": self.batch.text(), "image_path": self.image_path, "selected": True}
        
        products = Store.get_products()
        for i in range(len(products)):
             if products[i].get("selected"): Store.toggle_product(i)
                 
        Store.add_product(p)
        self.name.clear(); self.type.clear(); self.batch.clear(); self.image_path = ""
        self.lbl_img.setText("📷 Chưa chọn ảnh")
        self.lbl_img.setStyleSheet("font-style: italic; font-weight: 600;")

    def handle_cell_click(self, row, col):
        Store.toggle_product(row)

    def refresh_table(self):
        data = Store.get_products()
        self.table.blockSignals(True) 
        self.table.setRowCount(len(data))
        for i, p in enumerate(data):
            chk = QTableWidgetItem()
            chk.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            chk.setCheckState(Qt.Checked if p.get("selected") else Qt.Unchecked)
            self.table.setItem(i, 0, chk)
            self.table.setItem(i, 1, QTableWidgetItem(str(p.get("name", ""))))
            self.table.setItem(i, 2, QTableWidgetItem(str(p.get("type", ""))))
            self.table.setItem(i, 3, QTableWidgetItem(str(p.get("batch", ""))))
            
            img_path = p.get("image_path")
            if img_path == "Luồng Camera Trực Tiếp":
                pic_status = "🎥 Camera Live"
                pic_color = "#3b82f6" 
            elif img_path:
                pic_status = "✅ Đã tải lên"
                pic_color = "#10b981" 
            else:
                pic_status = "❌ Trống"
                pic_color = "#ef4444" 

            pic_item = QTableWidgetItem(pic_status)
            pic_item.setForeground(QColor(pic_color))
            pic_item.setFont(QFont("Segoe UI", 10, QFont.Bold))
            self.table.setItem(i, 4, pic_item)
            
        self.table.blockSignals(False)

    def trigger_ai(self):
        selected_products = Store.get_selected_products()
        if not selected_products:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng tick chọn 1 sản phẩm trong bảng!")
            return
        self.run_ai_callback(selected_products[0])