import os
from services.ai_model import QCModel

# Khởi tạo AI PyTorch
ml_model = QCModel()

class AIQualityChecker:
    @staticmethod
    def analyze(product: dict) -> dict:
        # BẠN NHẬP TRỰC TIẾP TIẾNG ANH (VD: "orange", "laptop")
        name = product.get("name", "").lower().strip()
        image_path = product.get("image_path", "")
        
        score = 100
        errors = []
        
        if image_path and os.path.exists(image_path):
            # AI QUÉT ẢNH VÀ TRẢ VỀ TIẾNG ANH
            detected_obj, confidence, is_defective = ml_model.predict_image(image_path)
            
            print(f"\n--- 👁️ CAMERA AI ĐANG NHÌN ---")
            print(f"Khai báo (Tiếng Anh): '{name}'")
            print(f"AI nhìn thấy: '{detected_obj}' (Tự tin: {confidence:.1f}%)")
            print(f"-------------------------------\n")
            
            # --- SO SÁNH TRỰC TIẾP 2 TỪ TIẾNG ANH ---
            # Nếu chữ bạn gõ không có trong tên AI nhìn ra (hoặc ngược lại) -> Báo lỗi
            if name not in detected_obj and detected_obj not in name:
                score -= 60
                errors.append(f"🚨 Sai loại: Khai báo '{name}' nhưng AI nhìn ra '{detected_obj}'")
            
            # --- KIỂM TRA HƯ HỎNG / DƠ BẨN ---
            if is_defective:
                score -= 40
                errors.append("🥀 Hư hỏng/Dơ bẩn: AI phát hiện vùng tối màu bất thường")

        score = max(0, min(100, score))
        status = "PASS" if score >= 75 else "FAIL"
        if 50 <= score < 75: status = "WARNING"

        if errors:
            reason = " | ".join(errors)
        else:
            reason = f"✅ Đạt chuẩn (AI: {detected_obj})" if 'detected_obj' in locals() else "✅ Đạt chuẩn"

        return {
            "product": product.get("name", "N/A"),
            "type": product.get("type", "N/A"),
            "batch": product.get("batch", "N/A"),
            "score": int(score),
            "status": status,
            "errors": errors,
            "reason": reason,
            "image_path": image_path
        }

    @staticmethod
    def analyze_batch(products: list) -> list:
        return [AIQualityChecker.analyze(p) for p in products]