import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QHBoxLayout,
    QStackedWidget, QFrame, QListWidget, QListWidgetItem, QAbstractItemView
)
from PySide6.QtGui import QColor, QPixmap, QFont, QIcon, QPixmapCache
from PySide6.QtCore import Qt, QTimer, QSize
from core.store import Store

# =====================================================================
# CUSTOM WIDGET: THẺ SẢN PHẨM (CARD)
# =====================================================================
class ProductCard(QFrame):
    def __init__(self, data, translations, is_dark_mode=False):
        super().__init__()
        self.setFixedSize(220, 280) 
        
        status = data.get("status", "")
        
        # --- THEME COLORS ---
        bg_color = "#1e293b" if is_dark_mode else "#ffffff"
        hover_bg = "#334155" if is_dark_mode else "#f8fafc"
        text_main = "#f8fafc" if is_dark_mode else "#1e293b"
        text_sub = "#94a3b8" if is_dark_mode else "#64748b"
        img_bg = "#0f172a" if is_dark_mode else "#f1f5f9"
        
        border_color = "#334155" if is_dark_mode else "#e2e8f0"
        if status == "PASS": border_color = "#10b981"
        elif status == "WARNING": border_color = "#f59e0b"
        elif status == "FAIL": border_color = "#ef4444"

        self.setStyleSheet(f"""
            ProductCard {{
                background-color: {bg_color};
                border-radius: 12px;
                border: 2px solid {border_color};
            }}
            ProductCard:hover {{
                background-color: {hover_bg};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # 1. ẢNH SẢN PHẨM (Có Fix Cache)
        img_label = QLabel()
        img_label.setFixedSize(196, 140)
        img_label.setAlignment(Qt.AlignCenter)
        img_label.setStyleSheet(f"background-color: {img_bg}; border-radius: 8px; border: none;")
        
        img_path = data.get("image_path", "")
        if img_path and os.path.exists(img_path):
            # Xóa cache để đảm bảo load đúng ảnh vừa tải lên/chụp
            QPixmapCache.clear() 
            pixmap = QPixmap(img_path).scaled(196, 140, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            img_label.setPixmap(pixmap)
        else:
            img_label.setText("NO IMAGE")
            img_label.setStyleSheet(f"color: {text_sub}; font-weight: bold; background-color: {img_bg};")
        
        # 2. TÊN SẢN PHẨM
        header_layout = QHBoxLayout()
        name_lbl = QLabel(data.get("product", "UNKNOWN").upper())
        name_lbl.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {text_main}; border: none; background: transparent;")
        
        score_lbl = QLabel(f"{data.get('score', 0)}%")
        score_lbl.setStyleSheet(f"font-size: 14px; font-weight: bold; color: {text_sub}; border: none; background: transparent;")
        
        header_layout.addWidget(name_lbl)
        header_layout.addStretch()
        header_layout.addWidget(score_lbl)

        # 3. TRẠNG THÁI
        status_lbl = QLabel(status)
        status_lbl.setAlignment(Qt.AlignCenter)
        status_lbl.setFixedHeight(26)
        
        if status == "PASS":
            status_lbl.setStyleSheet("background-color: #d1fae5; color: #059669; font-weight: bold; border-radius: 13px; font-size: 12px; border: none;")
        elif status == "WARNING":
            status_lbl.setStyleSheet("background-color: #fef3c7; color: #d97706; font-weight: bold; border-radius: 13px; font-size: 12px; border: none;")
        else:
            status_lbl.setStyleSheet("background-color: #fee2e2; color: #dc2626; font-weight: bold; border-radius: 13px; font-size: 12px; border: none;")

        # 4. LÝ DO
        reason_en = data.get("reason", "")
        reason_vn = reason_en
        for en, vn in translations.items():
            reason_vn = reason_vn.replace(en, vn)
        if status == "PASS": reason_vn = "✅ Đạt chuẩn QC"

        reason_lbl = QLabel(reason_vn)
        reason_lbl.setWordWrap(True)
        reason_lbl.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        reason_lbl.setStyleSheet(f"font-size: 11px; color: {text_sub}; border: none; background: transparent;")

        layout.addWidget(img_label)
        layout.addLayout(header_layout)
        layout.addWidget(status_lbl)
        layout.addWidget(reason_lbl)


# =====================================================================
# CỬA SỔ MONITOR CHÍNH
# =====================================================================
class MonitorWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📊 SCADA MONITOR - AI VISION GRID")
        self.resize(1050, 750)

        self.last_theme = None 
        self.current_scanned_count = -1 # Để khởi tạo vẽ lần đầu

        main_layout = QVBoxLayout(self)
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)

        self.lock_page = QWidget()
        self.setup_lock_page()
        self.monitor_page = QWidget()
        self.setup_monitor_page()

        self.stacked_widget.addWidget(self.lock_page)
        self.stacked_widget.addWidget(self.monitor_page)

        self.translations = {
            "QUALITY BELOW STANDARD": "CHẤT LƯỢNG DƯỚI CHUẨN",
            "Manufacturing variance detected": "Sai lệch kích thước/hình dáng",
            "Data inconsistency detected": "Dữ liệu AI không khớp",
            "Missing visual features": "Thiếu đặc điểm nhận dạng",
            "Surface defects detected": "Phát hiện vết xước/lỗi",
            "Color mismatch": "Sai lệch màu sắc"
        }

        self.apply_theme()
        Store.subscribe(self.refresh)
        
        self.check_login_timer = QTimer(self)
        self.check_login_timer.timeout.connect(self.check_login_status)
        self.check_login_timer.start(500) 

    def setup_lock_page(self):
        layout = QVBoxLayout(self.lock_page)
        self.lock_card = QFrame()
        self.lock_card.setFixedSize(450, 280)
        card_layout = QVBoxLayout(self.lock_card)
        icon = QLabel("🔒")
        icon.setStyleSheet("font-size: 65px; background: transparent;")
        icon.setAlignment(Qt.AlignCenter)
        self.lock_msg = QLabel("HỆ THỐNG GIÁM SÁT BỊ KHÓA\n\nVui lòng đăng nhập từ Control Panel.")
        self.lock_msg.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(icon)
        card_layout.addWidget(self.lock_msg)
        layout.addWidget(self.lock_card, alignment=Qt.AlignCenter)

    def setup_monitor_page(self):
        layout = QVBoxLayout(self.monitor_page)
        header_layout = QHBoxLayout()
        self.monitor_title = QLabel("📡 REALTIME VISION MONITOR")
        live_status = QLabel("● Live Scan")
        live_status.setStyleSheet("font-size: 14px; font-weight: bold; color: #10b981; background: #d1fae5; padding: 5px 12px; border-radius: 12px;")
        header_layout.addWidget(self.monitor_title)
        header_layout.addStretch()
        header_layout.addWidget(live_status)

        self.stat_frame = QFrame()
        stat_layout = QHBoxLayout(self.stat_frame)
        self.total = self._create_stat_label("📦 TỔNG QUÉT", "0", "#334155")
        self.pass_label = self._create_stat_label("✅ ĐẠT (PASS)", "0", "#10b981")
        self.fail = self._create_stat_label("⚠️ LỖI (FAIL)", "0", "#ef4444")
        self.rate = self._create_stat_label("📉 TỶ LỆ LỖI", "0.0%", "#f59e0b")
        stat_layout.addWidget(self.total)
        stat_layout.addWidget(self.pass_label)
        stat_layout.addWidget(self.fail)
        stat_layout.addWidget(self.rate)

        self.grid_view = QListWidget()
        self.grid_view.setViewMode(QListWidget.IconMode) 
        self.grid_view.setResizeMode(QListWidget.Adjust) 
        self.grid_view.setSpacing(15) 
        self.grid_view.setMovement(QListWidget.Static)
        self.grid_view.setSelectionMode(QAbstractItemView.NoSelection)

        layout.addLayout(header_layout)
        layout.addWidget(self.stat_frame)
        layout.addWidget(self.grid_view)

    def _create_stat_label(self, title, value, color):
        lbl = QLabel(f"{title}: {value}")
        lbl.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {color};")
        return lbl

    def apply_theme(self):
        is_dark = getattr(Store, 'is_dark_mode', False)
        self.last_theme = is_dark
        main_bg = "#0f172a" if is_dark else "#f8fafc"
        text_main = "#f8fafc" if is_dark else "#0f172a"
        text_sub = "#94a3b8" if is_dark else "#64748b"
        card_bg = "#1e293b" if is_dark else "white"
        border_color = "#334155" if is_dark else "#e2e8f0"

        self.setStyleSheet(f"QWidget {{ background-color: {main_bg}; }}")
        self.lock_card.setStyleSheet(f"background: {card_bg}; border-radius: 16px; border: 1px solid {border_color};")
        self.lock_msg.setStyleSheet(f"color: {text_sub}; font-weight: bold; background: transparent;")
        self.monitor_title.setStyleSheet(f"font-size: 24px; font-weight: 900; color: {text_main}; background: transparent;")
        self.stat_frame.setStyleSheet(f"background: {card_bg}; border-radius: 12px; border: 1px solid {border_color};")
        
        total_color = "#f8fafc" if is_dark else "#334155"
        self.total.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {total_color};")

        self.grid_view.setStyleSheet("QListWidget { background: transparent; border: none; }")

    def check_login_status(self):
        is_logged_in = getattr(Store, 'is_logged_in', False)
        if is_logged_in and self.stacked_widget.currentIndex() == 0:
            self.stacked_widget.setCurrentIndex(1)
            self.refresh()

    def refresh(self):
        # 1. Kiểm tra Theme
        current_theme = getattr(Store, 'is_dark_mode', False)
        if self.last_theme != current_theme:
            self.apply_theme()
            self.current_scanned_count = -1 # Ép vẽ lại toàn bộ khi đổi theme

        # 2. Kiểm tra đăng nhập
        if not getattr(Store, 'is_logged_in', False): return

        # 3. Lấy dữ liệu
        data = Store.get_results()
        total_data = len(data)
        
        passed = len([d for d in data if d.get("status") == "PASS"])
        failed = total_data - passed
        rate = (failed / total_data * 100) if total_data else 0

        self.total.setText(f"📦 TỔNG QUÉT: {total_data}")
        self.pass_label.setText(f"✅ ĐẠT (PASS): {passed}")
        self.fail.setText(f"⚠️ LỖI (FAIL): {failed}")
        self.rate.setText(f"📉 TỶ LỆ LỖI: {rate:.1f}%")

        # 4. Logic Vẽ Lưới (Fix lỗi hiển thị sai bằng cách vẽ lại toàn bộ)
        if total_data != self.current_scanned_count:
            self.grid_view.clear()
            QPixmapCache.clear() 
            
            # data[::-1] để ảnh mới nhất luôn ở ĐẦU danh sách
            for r in data[::-1]:
                card_widget = ProductCard(r, self.translations, is_dark_mode=current_theme)
                item = QListWidgetItem()
                item.setSizeHint(QSize(220, 280)) 
                self.grid_view.addItem(item)
                self.grid_view.setItemWidget(item, card_widget)
            
            self.current_scanned_count = total_data