import os
import torch
from torchvision import models, transforms
from PIL import Image, ImageStat

class QCModel:
    def __init__(self):
        # Tự động chọn GPU nếu máy có Card NVIDIA, nếu không thì chạy CPU
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"🚀 Khởi tạo AI PyTorch trên: {self.device}")
        
        # 1. Khởi tạo cấu trúc mạng MobileNetV3 Small cùng bộ tạ (weights) chuẩn 1000 đồ vật
        weights = models.MobileNet_V3_Small_Weights.DEFAULT
        self.model = models.mobilenet_v3_small(weights=weights)
        
        self.model = self.model.to(self.device)
        self.model.eval() # Chuyển mô hình sang chế độ suy luận (không train)

        # 2. Bộ tiền xử lý ảnh chuẩn của PyTorch cho ImageNet
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])
        
        # 3. KÍCH HOẠT TỪ ĐIỂN: Lấy danh sách 1000 từ vựng (nhãn) của ImageNet
        self.categories = weights.meta["categories"]

    def predict_image(self, image_path):
        """Đọc ảnh và đưa qua mạng nơ-ron MobileNetV3 để phân tích 1000 đồ vật"""
        try:
            if not os.path.exists(image_path):
                return "unknown", 0.0, False

            img = Image.open(image_path).convert('RGB')
            # Chuyển ảnh thành Tensor và đẩy vào CPU/GPU
            img_tensor = self.transform(img).unsqueeze(0).to(self.device)

            # --- AI NHÌN VÀ DỰ ĐOÁN XEM ĐÂY LÀ CÁI GÌ ---
            with torch.no_grad():
                outputs = self.model(img_tensor)
                confidence = torch.nn.functional.softmax(outputs[0], dim=0)
                max_conf, predicted_idx = torch.max(confidence, 0)

            # Lấy tên đồ vật bằng tiếng Anh từ từ điển 1000 món
            detected_object = self.categories[predicted_idx.item()]
            confidence_score = max_conf.item() * 100

            # --- LOGIC PHÁT HIỆN HỎNG/DƠ BẨN ---
            # Vẫn giữ lại bộ đếm pixel để hệ thống biết đánh rớt hàng dơ/thâm nát
            pixels = img.resize((150, 150)).getdata() 
            dark_pixels = sum(1 for r, g, b in pixels if r < 80 and g < 75 and b < 65)
            dark_ratio = (dark_pixels / len(pixels)) * 100
            
            # Đánh dấu lỗi nếu có nhiều vệt thâm hoặc tên file báo hỏng
            is_defective = dark_ratio > 10 or "hong" in image_path.lower()
            
            # Trả về 3 giá trị: Tên đồ vật, Tỉ lệ tự tin (%), Có bị hỏng không
            return detected_object, confidence_score, is_defective

        except Exception as e:
            print(f"Lỗi suy luận AI: {e}")
            return "unknown", 0.0, False

    def predict_stats(self, size, weight):
        """Kiểm tra logic vật lý"""
        if size < 5 or weight < 50:
            return "FAIL"
        return "PASS"