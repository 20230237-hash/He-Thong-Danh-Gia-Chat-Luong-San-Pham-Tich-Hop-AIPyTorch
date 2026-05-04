import random
import cv2  # Dùng để điều khiển Camera
import time # Tạo khoảng nghỉ cho Camera lấy nét
import os
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel, 
                               QPushButton, QStackedWidget, QSpacerItem, QSizePolicy, 
                               QLineEdit, QMessageBox)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QCursor, QPixmap

from core.store import Store
from ui.pages.settings_page import SettingsPage
from services.ai_checker import AIQualityChecker 
from ui.components.ai_overlay import AIScanOverlay 

from ui.pages.input_page import InputPage
from ui.pages.logs_page import LogsPage
from ui.pages.inventory_page import InventoryPage

# ==========================================
# CLASS ABOUT PAGE (Lấy từ DB)
# ==========================================
class AboutPage(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        
        # Đảm bảo DB có dữ liệu mặc định
        if self.db:
            self.db.init_default_support_info()
            db_data = self.db.get_support_info()
        else:
            db_data = {
                "app_name": "SCADA PRO", "version": "1.0", 
                "developer": "SCADA Team", "guide_text": "Không kết nối được Database."
            }

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        info_frame = QFrame()
        info_frame.setFixedSize(550, 420)
        info_frame.setStyleSheet("QFrame { background-color: #f8fafc; border-radius: 12px; border: 1px solid #e2e8f0; }")
        
        frame_layout = QVBoxLayout(info_frame)
        frame_layout.setAlignment(Qt.AlignCenter)
        frame_layout.setSpacing(15)

        logo = QLabel("🤖")
        logo.setStyleSheet("font-size: 80px; background: transparent; border: none;")
        logo.setAlignment(Qt.AlignCenter)

        title = QLabel(db_data["app_name"])
        title.setStyleSheet("font-size: 24px; font-weight: 900; color: #1e293b; background: transparent; border: none;")
        title.setAlignment(Qt.AlignCenter)

        version = QLabel(f"Phiên bản: {db_data['version']}\nPhát triển bởi: {db_data['developer']}")
        version.setStyleSheet("font-size: 15px; color: #64748b; background: transparent; border: none;")
        version.setAlignment(Qt.AlignCenter)

        guide_box = QFrame()
        guide_box.setStyleSheet("QFrame { background-color: #ffffff; border-radius: 8px; border: 1px solid #cbd5e1; padding: 15px; }")
        guide_layout = QVBoxLayout(guide_box)
        
        guide_title = QLabel("📖 Hướng dẫn nhanh:")
        guide_title.setStyleSheet("font-weight: bold; font-size: 15px; color: #334155; border: none;")
        
        guide_text = QLabel(db_data["guide_text"])
        guide_text.setStyleSheet("font-size: 14px; color: #475569; line-height: 1.6; border: none;")
        
        guide_layout.addWidget(guide_title)
        guide_layout.addWidget(guide_text)

        frame_layout.addWidget(logo); frame_layout.addWidget(title)
        frame_layout.addWidget(version); frame_layout.addSpacing(15)
        frame_layout.addWidget(guide_box)
        layout.addWidget(info_frame)


# ==========================================
# CLASS CONTROL WINDOW CHÍNH
# ==========================================
class ControlWindow(QWidget):
    def __init__(self, db_manager=None):
        super().__init__()
        self.db = db_manager # Lưu db_manager để dùng cho trang About và Phân quyền
        
        self.setWindowTitle("⚡ SCADA PRO - Hệ thống Quét AI")
        self.resize(1280, 800)
        
        self.setStyleSheet("""
            QWidget { font-family: 'Segoe UI', Arial, sans-serif; }
            QLineEdit { padding: 10px; border: 1px solid #cbd5e1; border-radius: 6px; font-size: 14px; }
            QLineEdit:focus { border: 2px solid #2563eb; }
            QPushButton#btnPrimary { background-color: #2563eb; color: white; border: none; padding: 10px; border-radius: 6px; font-weight: bold; }
            QPushButton#btnPrimary:hover { background-color: #1d4ed8; }
            QPushButton#btnRun { background-color: #10b981; color: white; border: none; padding: 10px; border-radius: 6px; font-weight: bold; font-size: 14px; letter-spacing: 0.5px; }
            QPushButton#btnRun:hover { background-color: #059669; }
            
            QTableWidget { 
                background-color: transparent; 
                alternate-background-color: rgba(255, 255, 255, 0.05); 
                gridline-color: #475569; 
                border: 1px solid #475569; 
                border-radius: 8px; 
            }
            QHeaderView::section { 
                background-color: #1e293b; 
                padding: 12px; 
                border: none; 
                border-bottom: 2px solid #334155; 
                font-weight: 800; 
                color: #94a3b8; 
                text-transform: uppercase; 
                font-size: 11px; 
            }
        """)

        self.current_product = None
        self.main_stack = QStackedWidget(self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.main_stack)

        self.login_page = QWidget(); self.setup_login_page()
        self.dashboard_page = QWidget(); self.setup_dashboard_page()
        self.vision_page = QWidget(); self.setup_vision_page()

        self.main_stack.addWidget(self.login_page)       # Index 0
        self.main_stack.addWidget(self.dashboard_page)   # Index 1
        self.main_stack.addWidget(self.vision_page)      # Index 2

    # --- 1. GIAO DIỆN LOGIN ---
    def setup_login_page(self):
        layout = QVBoxLayout(self.login_page)
        layout.setAlignment(Qt.AlignCenter)
        card = QFrame(); card.setFixedSize(420, 360)
        card.setStyleSheet("background: white; border-radius: 16px; border: 1px solid #e2e8f0;")
        card_layout = QVBoxLayout(card); card_layout.setSpacing(20); card_layout.setContentsMargins(40, 40, 40, 40)

        title = QLabel("🔒 SYSTEM LOGIN")
        title.setStyleSheet("font-size: 20px; color: #0f172a; font-weight: 900; letter-spacing: 1px;")
        title.setAlignment(Qt.AlignCenter)
        
        self.txt_user = QLineEdit(); self.txt_user.setPlaceholderText("Username")
        self.txt_pass = QLineEdit(); self.txt_pass.setPlaceholderText("Password"); self.txt_pass.setEchoMode(QLineEdit.Password)
        
        btn = QPushButton("SIGN IN"); btn.setObjectName("btnPrimary"); btn.setFixedHeight(45)
        btn.clicked.connect(self.check_login); btn.setCursor(Qt.PointingHandCursor)
        
        card_layout.addWidget(title); card_layout.addWidget(self.txt_user)
        card_layout.addWidget(self.txt_pass); card_layout.addWidget(btn)
        layout.addWidget(card, alignment=Qt.AlignCenter)

    # ---> SỬA ĐỔI: KẾT NỐI DB ĐỂ KIỂM TRA ĐĂNG NHẬP
    def check_login(self):
        username = self.txt_user.text().strip()
        password = self.txt_pass.text().strip()
        
        if not self.db:
            QMessageBox.critical(self, "Lỗi Hệ thống", "Mất kết nối Database!")
            return

        role = self.db.verify_login(username, password)

        if role: # Trả về 'Admin' hoặc 'Operator'
            Store.is_logged_in = True
            Store.current_role = role
            
            self.apply_role_permissions() # Áp dụng phân quyền UI
            
            self.main_stack.setCurrentIndex(1)
        else: 
            QMessageBox.critical(self, "Từ chối truy cập", "Sai tài khoản hoặc mật khẩu!")

    # --- 2. GIAO DIỆN DASHBOARD ---
    def setup_dashboard_page(self):
        layout = QHBoxLayout(self.dashboard_page); layout.setContentsMargins(0, 0, 0, 0); layout.setSpacing(0)

        sidebar = QFrame(); sidebar.setFixedWidth(260)
        sidebar.setStyleSheet("QFrame { background-color: #0f172a; border-right: 1px solid #1e293b; }")
        sidebar_layout = QVBoxLayout(sidebar); sidebar_layout.setContentsMargins(15, 30, 15, 30)

        app_title = QLabel("⚡ SCADA PRO"); app_title.setStyleSheet("color: white; font-size: 22px; font-weight: 900; letter-spacing: 2px;")
        app_title.setAlignment(Qt.AlignCenter)
        sidebar_layout.addWidget(app_title); sidebar_layout.addSpacing(30)

        self.nav_buttons = []
        self.btn_nav_input = self.create_nav_btn("📥 Khai báo & Quét", 0)
        self.btn_nav_logs = self.create_nav_btn("📋 Nhật ký QC", 1)
        self.btn_nav_inv = self.create_nav_btn("🏭 Tổng quan Kho", 2)
        self.btn_nav_settings = self.create_nav_btn("⚙️ Cài đặt Hệ thống", 3)
        self.btn_nav_about = self.create_nav_btn("ℹ️ Thông tin hỗ trợ", 4) 

        sidebar_layout.addWidget(self.btn_nav_input)
        sidebar_layout.addWidget(self.btn_nav_logs)
        sidebar_layout.addWidget(self.btn_nav_inv)
        sidebar_layout.addWidget(self.btn_nav_settings)
        sidebar_layout.addWidget(self.btn_nav_about) 
        
        sidebar_layout.addSpacerItem(QSpacerItem(20, 40, QSizePolicy.Minimum, QSizePolicy.Expanding))

        btn_logout = QPushButton("🚪 Đăng xuất"); btn_logout.setCursor(Qt.PointingHandCursor)
        btn_logout.setStyleSheet("QPushButton { color: #ef4444; border: 1px solid #ef4444; border-radius: 8px; padding: 12px; font-weight: bold; } QPushButton:hover { background-color: #ef4444; color: white; }")
        btn_logout.clicked.connect(self.logout)
        sidebar_layout.addWidget(btn_logout)

        content_frame = QFrame()
        content_frame.setObjectName("MainContent") 
        content_layout = QVBoxLayout(content_frame); content_layout.setContentsMargins(30, 30, 30, 30)

        self.content_stack = QStackedWidget()
        self.page_input = InputPage(self.start_ai_flow) 
        self.page_logs = LogsPage()
        self.page_inv = InventoryPage()
        self.page_settings = SettingsPage()
        self.page_about = AboutPage(self.db) 

        self.content_stack.addWidget(self.page_input)
        self.content_stack.addWidget(self.page_logs)
        self.content_stack.addWidget(self.page_inv)
        self.content_stack.addWidget(self.page_settings)
        self.content_stack.addWidget(self.page_about) 
        
        content_layout.addWidget(self.content_stack)

        layout.addWidget(sidebar); layout.addWidget(content_frame, 1)
        self.switch_dashboard_page(0)

    def create_nav_btn(self, text, index):
        btn = QPushButton(text); btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda _, i=index: self.switch_dashboard_page(i))
        self.nav_buttons.append(btn)
        return btn

    def switch_dashboard_page(self, index):
        self.content_stack.setCurrentIndex(index)
        active_css = "QPushButton { background-color: #2563eb; color: white; border: none; border-radius: 8px; padding: 12px 15px; font-size: 15px; font-weight: bold; text-align: left; }"
        inactive_css = "QPushButton { background-color: transparent; color: #94a3b8; border: none; border-radius: 8px; padding: 12px 15px; font-size: 15px; font-weight: bold; text-align: left; } QPushButton:hover { background-color: #1e293b; color: #f8fafc; }"
        for i, btn in enumerate(self.nav_buttons):
            btn.setStyleSheet(active_css if i == index else inactive_css)

    # ---> THÊM MỚI: HÀM ẨN/HIỆN GIAO DIỆN THEO QUYỀN <---
    def apply_role_permissions(self):
        role = Store.current_role
        
        if role == "Operator":
            # Công nhân không được thấy Kho và Cài đặt
            self.btn_nav_inv.setVisible(False)
            self.btn_nav_settings.setVisible(False)
            print("RBAC: Kích hoạt chế độ Operator (Ẩn cài đặt & kho).")
        else:
            # Admin thấy tất cả
            self.btn_nav_inv.setVisible(True)
            self.btn_nav_settings.setVisible(True)
            print("RBAC: Kích hoạt chế độ Admin (Toàn quyền).")
            
        # Đưa người dùng về trang mặc định (Khai báo & Quét)
        self.switch_dashboard_page(0)

    def logout(self):
        Store.is_logged_in = False
        Store.current_role = None # Xóa trạng thái quyền
        self.main_stack.setCurrentIndex(0)
        self.txt_pass.clear()

    # --- 3. GIAO DIỆN QUÉT AI (VISION) ---
    def setup_vision_page(self):
        layout = QVBoxLayout(self.vision_page)
        layout.setAlignment(Qt.AlignCenter)
        
        self.lbl_vision_title = QLabel("🔍 AI VISION SYSTEM ANALYZING...")
        self.lbl_vision_title.setStyleSheet("font-size: 24px; color: #2563eb; font-weight: 900; letter-spacing: 1px;")
        
        self.vision_frame = QFrame()
        self.vision_frame.setFixedSize(400, 400)
        self.vision_frame.setStyleSheet("border: 3px solid #3b82f6; background: #f1f5f9; border-radius: 12px;")
        
        self.img_display = QLabel(self.vision_frame)
        self.img_display.setFixedSize(394, 394)
        self.img_display.setAlignment(Qt.AlignCenter)
        self.img_display.setScaledContents(True)
        
        self.scan_overlay = AIScanOverlay(self.vision_frame)

        self.lbl_status_ai = QLabel("STATUS: WAITING")
        self.lbl_status_ai.setStyleSheet("font-size: 18px; color: #64748b; font-weight: bold; margin-top: 15px;")

        layout.addWidget(self.lbl_vision_title, alignment=Qt.AlignCenter)
        layout.addWidget(self.vision_frame, alignment=Qt.AlignCenter)
        layout.addWidget(self.lbl_status_ai, alignment=Qt.AlignCenter)

    def start_ai_flow(self, product_data):
        self.current_product = product_data
        self.main_stack.setCurrentIndex(2) 
        
        # 1. KIỂM TRA NGUỒN VÀ BẬT CAMERA NẾU CẦN
        if Store.camera_source in ["webcam", "rtsp"]:
            self.lbl_status_ai.setText("📷 ĐANG KẾT NỐI CAMERA...")
            source = 0 if Store.camera_source == "webcam" else Store.rtsp_url
            cap = cv2.VideoCapture(source)
            
            if cap.isOpened():
                time.sleep(0.5) # Chờ camera sáng lên
                ret, frame = cap.read()
                if ret:
                    path = "temp_capture.jpg"
                    cv2.imwrite(path, frame)
                    self.current_product["image_path"] = path
                cap.release()
            else:
                QMessageBox.warning(self, "Lỗi", "Không thể mở nguồn Camera!")

        # 2. HIỂN THỊ ẢNH LÊN MÀN HÌNH QUÉT
        img_path = self.current_product.get("image_path")
        if img_path and os.path.exists(img_path): 
            self.img_display.setPixmap(QPixmap(img_path))
        else:
            self.img_display.setText("KHÔNG CÓ ẢNH")

        # 3. BẬT HIỆU ỨNG QUÉT
        self.scan_overlay.start_scan()
        self.lbl_status_ai.setText("⏳ AI ĐANG XỬ LÝ ẢNH...")
        self.lbl_status_ai.setStyleSheet("font-size: 18px; color: #f59e0b; font-weight: bold;")
        
        # Giữ nguyên logic Timer 2.5s của bạn
        QTimer.singleShot(2500, self.process_ai_result)

    def process_ai_result(self):
        p = self.current_product
        self.scan_overlay.stop_scan()
        
        try:
            ai_result = AIQualityChecker.analyze(p)
            
            product_name = ai_result.get("product", p.get("name", "N/A")).upper()
            score = ai_result.get("score", 0)
            status = ai_result.get("status", "FAIL")
            reason = ai_result.get("reason", "Lỗi không xác định")
            
        except Exception as e:
            print("Lỗi khi chạy AI Checker:", e)
            product_name = p.get("name", "N/A").upper()
            score = 0; status = "ERROR"; reason = f"Lỗi AI: {str(e)}"

        final_data = {
            "product": product_name,
            "batch": p.get("batch", "N/A"), 
            "score": score, 
            "status": status, 
            "reason": reason, 
            "image_path": p.get("image_path", "")
        }
        
        Store.add_result(final_data) 
        
        if status == "PASS": color = "#10b981"
        elif status == "WARNING": color = "#f59e0b"
        else: color = "#ef4444"
            
        self.lbl_status_ai.setStyleSheet(f"font-size: 20px; color: {color}; font-weight: 900;")
        self.lbl_status_ai.setText(f"KẾT QUẢ: {status} ({score} Điểm)")
        
        QTimer.singleShot(1500, self.finish_ai_flow)

    def finish_ai_flow(self):
        self.main_stack.setCurrentIndex(1) 
        self.switch_dashboard_page(1)