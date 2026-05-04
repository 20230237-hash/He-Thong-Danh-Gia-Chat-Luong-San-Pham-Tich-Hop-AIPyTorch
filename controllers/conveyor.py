import time
import threading

from core.store import Store
from services.ai_checker import AIQualityChecker
from database.db_manager import DBManager


class ConveyorController:

    def __init__(self):
        self.db = DBManager()
        self.is_running = False
        self.lock = threading.Lock()

        # 🔥 SCADA STATES
        self.paused = False

    # =========================
    # START
    # =========================
    def start(self, delay: float = 1.0, callback=None):

        with self.lock:
            if self.is_running:
                return
            self.is_running = True
            self.paused = False

        def run():

            try:
                # ❌ KHÔNG CLEAR RESULTS → giữ lịch sử SCADA

                products = Store.get_selected_products()

                if not products:
                    self.is_running = False
                    return

                total = len(products)

                for index, product in enumerate(products):

                    # STOP CHECK
                    with self.lock:
                        if not self.is_running:
                            break

                    # PAUSE SUPPORT
                    while True:
                        with self.lock:
                            if not self.paused:
                                break
                        time.sleep(0.2)

                    # =========================
                    # AI PROCESS
                    # =========================
                    try:
                        result = AIQualityChecker.analyze(product)
                    except Exception as e:
                        result = {
                            "product": product.get("name", "UNKNOWN"),
                            "status": "ERROR",
                            "score": 0,
                            "errors": [str(e)]
                        }

                    # =========================
                    # STORE
                    # =========================
                    Store.add_result(result)

                    # =========================
                    # DB SAFE
                    # =========================
                    try:
                        self.db.add_result(result)
                    except Exception:
                        pass

                    # =========================
                    # UI CALLBACK
                    # =========================
                    if callback:
                        try:
                            callback(result, index + 1, total)
                        except Exception:
                            pass

                    time.sleep(delay)

            finally:
                with self.lock:
                    self.is_running = False
                    self.paused = False

        threading.Thread(target=run, daemon=True).start()

    # =========================
    # STOP
    # =========================
    def stop(self):
        with self.lock:
            self.is_running = False

    # =========================
    # PAUSE / RESUME
    # =========================
    def pause(self):
        with self.lock:
            self.paused = True

    def resume(self):
        with self.lock:
            self.paused = False

    # =========================
    # RESET
    # =========================
    def reset(self):
        self.stop()
        with Store.lock:
            Store.results.clear()

    # =========================
    # STATUS
    # =========================
    def status(self):
        return {
            "running": self.is_running,
            "paused": self.paused,
            "total_products": len(Store.get_selected_products()),
            "processed": len(Store.get_results())
        }