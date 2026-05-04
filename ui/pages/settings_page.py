from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, 
                               QLabel, QRadioButton, QLineEdit, QSlider, 
                               QPushButton, QSpacerItem, QSizePolicy, QMessageBox,QApplication)
from PySide6.QtCore import Qt
from core.store import Store

class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(25)

        title = QLabel("⚙️ CÀI ĐẶT HỆ THỐNG")
        title.setStyleSheet("font-size: 24px; font-weight: 900; color: #0f172a;")
        layout.addWidget(title)

        # 1. KHỐI CAMERA
        cam_group = QGroupBox("Nguồn Cấp Ảnh (Camera / Video)")
        cam_layout = QVBoxLayout(cam_group); cam_layout.setSpacing(10); cam_layout.setContentsMargins(20, 25, 20, 20)

        self.radio_upload = QRadioButton("Tải lên hình ảnh thủ công (Upload local)")
        self.radio_webcam = QRadioButton("Sử dụng Webcam Laptop (Auto-capture)")
        self.radio_rtsp = QRadioButton("Kết nối Camera IP Nhà máy (RTSP Stream)")
        
        # Load giá trị từ Store
        if Store.camera_source == "upload": self.radio_upload.setChecked(True)
        elif Store.camera_source == "webcam": self.radio_webcam.setChecked(True)
        else: self.radio_rtsp.setChecked(True)

        self.txt_rtsp = QLineEdit()
        self.txt_rtsp.setPlaceholderText("Ví dụ: rtsp://admin:123456@192.168.1.100:554/stream")
        self.txt_rtsp.setText(Store.rtsp_url)
        self.txt_rtsp.setEnabled(self.radio_rtsp.isChecked())

        # Logic: Chỉ bật ô nhập RTSP khi tích chọn Camera IP
        self.radio_rtsp.toggled.connect(self.txt_rtsp.setEnabled)

        cam_layout.addWidget(self.radio_upload)
        cam_layout.addWidget(self.radio_webcam)
        cam_layout.addWidget(self.radio_rtsp)
        cam_layout.addWidget(self.txt_rtsp)
        layout.addWidget(cam_group)

        # 2. KHỐI AI
        ai_group = QGroupBox("Cấu Hình Model AI")
        ai_layout = QVBoxLayout(ai_group); ai_layout.setContentsMargins(20, 25, 20, 20)

        self.lbl_threshold = QLabel(f"Ngưỡng Confidence (Độ tự tin) tối thiểu để đạt PASS: {Store.ai_threshold}%")
        self.lbl_threshold.setStyleSheet("font-weight: bold; color: #2563eb;")
        
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(50, 100) # Thanh trượt từ 50% đến 100%
        self.slider.setValue(Store.ai_threshold)
        self.slider.valueChanged.connect(self.update_threshold_label)

        ai_layout.addWidget(self.lbl_threshold)
        ai_layout.addWidget(self.slider)
        layout.addWidget(ai_group)

        # 3. KHỐI GIAO DIỆN UI
        ui_group = QGroupBox("Giao Diện Hệ Thống")
        ui_layout = QHBoxLayout(ui_group); ui_layout.setContentsMargins(20, 25, 20, 20)

        self.btn_theme = QPushButton("🌙 Kích Hoạt Dark Mode Toàn Diện")
        self.btn_theme.setCursor(Qt.PointingHandCursor)
        self.btn_theme.setStyleSheet("padding: 10px 20px; font-weight: bold; background-color: #1e293b; color: white; border-radius: 6px;")
        self.btn_theme.clicked.connect(self.toggle_theme)

        ui_layout.addWidget(self.btn_theme)
        ui_layout.addStretch()
        layout.addWidget(ui_group)

        # 4. NÚT LƯU
        btn_save = QPushButton("💾 LƯU CẤU HÌNH")
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setStyleSheet("background-color: #10b981; color: white; font-weight: 900; padding: 15px; border-radius: 8px; font-size: 16px;")
        btn_save.clicked.connect(self.save_settings)

        layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))
        layout.addWidget(btn_save)

    def update_threshold_label(self, val):
        self.lbl_threshold.setText(f"Ngưỡng Confidence (Độ tự tin) tối thiểu để đạt PASS: {val}%")

    def toggle_theme(self):
        Store.is_dark_mode = not Store.is_dark_mode
        from PySide6.QtWidgets import QApplication # Import dự phòng nếu bạn quên
        app = QApplication.instance() 

        if Store.is_dark_mode:
            # --- CHẾ ĐỘ DARK MODE ---
            self.btn_theme.setText("☀️ Quay Về Light Mode")
            self.btn_theme.setStyleSheet("padding: 10px 20px; font-weight: bold; background-color: #f59e0b; color: white; border-radius: 6px;")
            
            dark_qss = """
                QWidget { background-color: #121212; color: #e0e0e0; font-family: Arial; }
                #MainContent { background-color: #121212; }
                
                /* Tiêu đề trang */
                #PageTitle { color: #10b981; }
                
                QLabel { background-color: transparent; color: #ffffff; font-size: 14px; }
                
                QGroupBox { color: #10b981; border: 1px solid #333333; margin-top: 15px; font-weight: bold; font-size: 16px; border-radius: 8px;}
                QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
                
                /* Xử lý triệt để Bảng (Table) */
                QTableWidget, QTableView { 
                    background-color: #1e1e1e; 
                    color: #ffffff; 
                    gridline-color: #333333; 
                    border: 1px solid #333333; 
                    selection-background-color: #10b981;
                    selection-color: #ffffff;
                }
                QHeaderView::section { 
                    background-color: #2d2d2d; 
                    color: #10b981; 
                    padding: 8px; 
                    font-weight: bold; 
                    border: 1px solid #333333; 
                }
                QTableCornerButton::section { background-color: #2d2d2d; border: 1px solid #333333; }
                
                QLineEdit { background-color: #2d2d2d; color: #ffffff; border: 1px solid #444444; padding: 8px; border-radius: 4px; font-size: 14px;}
                QRadioButton { font-size: 14px; color: #e0e0e0; spacing: 8px; }
                QSlider::groove:horizontal { background: #333333; height: 8px; border-radius: 4px; }
                QSlider::handle:horizontal { background: #10b981; width: 16px; margin: -4px 0; border-radius: 8px; }
            """
            app.setStyleSheet(dark_qss)
            
        else:
            # --- CHẾ ĐỘ LIGHT MODE ---
            self.btn_theme.setText("🌙 Kích Hoạt Dark Mode Toàn Diện")
            self.btn_theme.setStyleSheet("padding: 10px 20px; font-weight: bold; background-color: #1e293b; color: white; border-radius: 6px;")
            
            light_qss = """
                QWidget { background-color: transparent; color: #334155; font-family: Arial; }
                #MainContent { background-color: #f8fafc; }
                #PageTitle { color: #1e293b; }
                
                QLabel { font-size: 14px; color: #334155; }
                QGroupBox { font-size: 16px; font-weight: bold; color: #1e293b; border: 2px solid #cbd5e1; border-radius: 8px; margin-top: 15px; }
                QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; }
                
                QTableWidget, QTableView { 
                    background-color: #ffffff; 
                    color: #000000; 
                    gridline-color: #cbd5e1; 
                    selection-background-color: #3b82f6;
                    border: 1px solid #cbd5e1;
                }
                QHeaderView::section { background-color: #f1f5f9; color: #334155; padding: 8px; font-weight: bold; border: 1px solid #cbd5e1; }
                
                QLineEdit { background-color: #ffffff; padding: 8px; border: 1px solid #cbd5e1; border-radius: 4px; font-size: 14px; color: #000000; }
                QSlider::groove:horizontal { background: #cbd5e1; height: 8px; border-radius: 4px; }
                QSlider::handle:horizontal { background: #2563eb; width: 16px; margin: -4px 0; border-radius: 8px; }
            """
            app.setStyleSheet(light_qss)
    def save_settings(self):
        # 1. Cập nhật các giá trị vào Store
        Store.ai_threshold = self.slider.value()
        
        if self.radio_upload.isChecked(): 
            Store.camera_source = "upload"
        elif self.radio_webcam.isChecked(): 
            Store.camera_source = "webcam"
        else: 
            Store.camera_source = "rtsp"
            Store.rtsp_url = self.txt_rtsp.text()
            
        # 2. ĐÁNH KẺNG THÔNG BÁO: Gọi notify để các màn hình khác tự động cập nhật!
        Store.notify()
            
        # 3. Hiển thị thông báo thành công
        QMessageBox.information(self, "Thành công", "Đã lưu cấu hình hệ thống thành công!\nCác thay đổi sẽ được áp dụng cho đợt quét tiếp theo.")