import json
import os
import threading
import time
from enum import Enum


class CrawlStatus(Enum):
    """Lớp Enum để định nghĩa các trạng thái của quá trình thu thập."""

    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"


class CrawlState:
    """Lớp Singleton để quản lý trạng thái và tiến độ thu thập."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        """Đảm bảo chỉ có một thể hiện của CrawlState."""
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialize()
            return cls._instance

    def _initialize(self):
        """Khởi tạo các thuộc tính trạng thái thu thập."""
        self.status = CrawlStatus.IDLE
        self.crawl_thread = None
        self.current_city = ""
        self.current_category = ""
        self.current_page = 0
        self.pause_event = threading.Event()
        self.stop_event = threading.Event()
        self.pause_event.set()  # Không tạm dừng ban đầu
        self._load_state()

    def _load_state(self):
        """Tải trạng thái thu thập từ file progress.json nếu tồn tại."""
        try:
            if (
                os.path.exists("../progress.json")
                and os.path.getsize("../progress.json") > 0
            ):
                with open(
                    "../progress.json", "r", encoding="utf-8"
                ) as file:
                    state = json.load(file)
                    self.status = CrawlStatus(state.get("status", "idle"))
                    self.current_city = state.get("current_city", "")
                    self.current_category = state.get(
                        "current_category", ""
                    )
                    self.current_page = state.get("current_page", 0)
        except Exception as error:
            print(f"Lỗi khi tải trạng thái: {error}")

    def _save_state(self):
        """Lưu trạng thái hiện tại của quá trình thu thập vào progress.json."""
        try:
            with open("../progress.json", "w", encoding="utf-8") as file:
                json.dump(
                    {
                        "status": self.status.value,
                        "current_city": self.current_city,
                        "current_category": self.current_category,
                        "current_page": self.current_page,
                        "timestamp": time.time(),
                    },
                    file,
                    ensure_ascii=False,
                    indent=2,
                )
        except Exception as error:
            print(f"Lỗi khi lưu trạng thái: {error}")

    def set_running(self, thread=None):
        """Đặt trạng thái thu thập sang đang chạy."""
        self.status = CrawlStatus.RUNNING
        self.crawl_thread = thread
        self.pause_event.set()  # Đảm bảo không bị tạm dừng
        self.stop_event.clear()  # Đảm bảo không bị dừng
        self._save_state()

    def set_paused(self):
        """Tạm dừng quá trình thu thập nếu đang chạy."""
        if self.status == CrawlStatus.RUNNING:
            self.status = CrawlStatus.PAUSED
            self.pause_event.clear()  # Đặt cờ tạm dừng
            self._save_state()
            return True
        return False

    def set_resumed(self):
        """Tiếp tục quá trình thu thập nếu đang tạm dừng."""
        if self.status == CrawlStatus.PAUSED:
            self.status = CrawlStatus.RUNNING
            self.pause_event.set()  # Xóa cờ tạm dừng
            self._save_state()
            return True
        return False

    def set_stopped(self):
        """Dừng quá trình thu thập nếu đang chạy hoặc tạm dừng."""
        if self.status in [CrawlStatus.RUNNING, CrawlStatus.PAUSED]:
            self.status = CrawlStatus.STOPPED
            self.stop_event.set()  # Đặt cờ dừng
            self.pause_event.set()  # Đảm bảo không bị chặn bởi tạm dừng
            self._save_state()
            return True
        return False

    def set_idle(self):
        """Đặt lại trạng thái thu thập về nhàn rỗi."""
        self.status = CrawlStatus.IDLE
        self.current_city = ""
        self.current_category = ""
        self.current_page = 0
        self.pause_event.set()
        self.stop_event.clear()
        self._save_state()

    def update_progress(self, city="", category="", page=0):
        """Cập nhật thông tin tiến độ thu thập."""
        self.current_city = city
        self.current_category = category
        self.current_page = page
        self._save_state()

    def get_status(self):
        """Trả về thông tin trạng thái hiện tại của quá trình thu thập."""
        return {
            "status": self.status.value,
            "current_city": self.current_city,
            "current_category": self.current_category,
            "current_page": self.current_page,
        }

    def should_pause(self):
        """Kiểm tra xem quá trình thu thập có cần tạm dừng không."""
        return not self.pause_event.is_set()

    def should_stop(self):
        """Kiểm tra xem quá trình thu thập có cần dừng không."""
        return self.stop_event.is_set()

    def wait_if_paused(self):
        """Đợi nếu quá trình thu thập đang tạm dừng."""
        self.pause_event.wait()
