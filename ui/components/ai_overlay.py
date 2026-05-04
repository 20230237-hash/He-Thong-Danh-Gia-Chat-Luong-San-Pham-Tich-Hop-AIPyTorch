from PySide6.QtWidgets import QWidget
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QPainter, QColor, QLinearGradient

class AIScanOverlay(QWidget):
    def __init__(self, parent):
        # Đặt overlay nằm đè lên parent (Khung chứa ảnh)
        super().__init__(parent)
        self.resize(parent.size())
        self.setAttribute(Qt.WA_TransparentForMouseEvents) # Không cản trở click chuột
        
        self.scan_line_y = 0
        self.direction = 1
        self.is_scanning = False
        
        # Timer để tạo hiệu ứng chuyển động mượt mà (chạy mỗi 15ms)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate_scan)
        
        self.hide() # Ẩn đi khi chưa quét

    def start_scan(self):
        """Bật hiệu ứng quét laser"""
        self.scan_line_y = 0
        self.direction = 1
        self.is_scanning = True
        self.show()
        self.timer.start(15)

    def stop_scan(self):
        """Tắt hiệu ứng quét"""
        self.is_scanning = False
        self.timer.stop()
        self.hide()

    def animate_scan(self):
        """Tính toán vị trí vạch laser di chuyển lên xuống"""
        # Tốc độ di chuyển của vạch laser (pixel)
        speed = 6 
        self.scan_line_y += speed * self.direction
        
        # Đảo chiều khi chạm đỉnh hoặc đáy khung
        if self.scan_line_y >= self.height() - 5:
            self.direction = -1
        elif self.scan_line_y <= 0:
            self.direction = 1
            
        self.update() # Vẽ lại khung hình

    def paintEvent(self, event):
        """Vẽ vạch laser và vùng sáng mờ"""
        if not self.is_scanning: return
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        w = self.width()
        y = self.scan_line_y
        
        # 1. Vẽ vùng sáng mờ bám theo laser (Gradient)
        gradient = QLinearGradient(0, y - 40, 0, y)
        if self.direction == -1: # Nếu đang chạy lên thì lật gradient lại
            gradient = QLinearGradient(0, y, 0, y + 40)
            
        gradient.setColorAt(0, QColor(16, 185, 129, 0))   # Xanh lá trong suốt
        gradient.setColorAt(1, QColor(16, 185, 129, 60))  # Xanh lá nhạt
        
        painter.fillRect(0, max(0, y - 40) if self.direction == 1 else y, 
                         w, 40, gradient)

        # 2. Vẽ vạch Laser chính (Màu xanh đậm, phát sáng)
        painter.fillRect(0, y, w, 3, QColor(16, 185, 129, 255)) # Mã màu lục ngọc bảo #10b981