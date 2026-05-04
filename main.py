import sys
import os

# TRỌNG TÂM FIX LỖI: Thêm thư mục gốc vào path TRƯỚC KHI import các file giao diện
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication

from ui.control_window import ControlWindow
from ui.monitor_window import MonitorWindow

# ---> ĐÃ FIX LỖI Ở ĐÂY: Trỏ đúng vào file db_manager.py trong thư mục database
from database.db_manager import DBManager 


class App:
    def __init__(self):
        # Khởi tạo Database trước khi gọi giao diện
        self.db = DBManager()
        
        # Truyền biến self.db vào ControlWindow
        self.control = ControlWindow(db_manager=self.db)
        
        self.monitor = MonitorWindow()

    def run(self):
        self.control.show()
        self.monitor.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    system = App()
    system.run()

    sys.exit(app.exec())