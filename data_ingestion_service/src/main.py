import os
import time
import schedule
import requests
from dotenv import load_dotenv
from ingest_data import process_done_files

# Tải biến môi trường
load_dotenv()

# Cấu hình cho dịch vụ ingestion
DB_API_URL = os.environ.get("DB_API_URL", "")
API_ENDPOINT = "/api/v1/stores/sync"
CHECK_INTERVAL_SECONDS = 10
SCHEDULE_SLEEP_SECONDS = 1
HEADERS = {"Content-Type": "application/json"}
ERROR_PREFIX = "Lỗi: "


def send_to_database(all_stores: list) -> int:
    """Gửi dữ liệu cửa hàng tới API cơ sở dữ liệu và trả về số bản ghi đã thêm."""
    if not DB_API_URL:
        print(
            f"{ERROR_PREFIX}Không tìm thấy DB_API_URL trong biến môi trường"
        )
        return 0

    try:
        response = requests.post(
            f"{DB_API_URL}{API_ENDPOINT}", json=all_stores, headers=HEADERS
        )

        if response.status_code == 200:
            result = int(response.text) if response.text.isdigit() else 0
            return result
        else:
            print(
                f"{ERROR_PREFIX}Gửi dữ liệu thất bại: {response.status_code} - {response.text}"
            )
            return 0

    except Exception as error:
        print(f"{ERROR_PREFIX}Kết nối tới API: {error}")
        return 0


def job():
    """Kiểm tra và xử lý dữ liệu mới theo lịch trình."""
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    print(f"\n[{timestamp}] Đang kiểm tra dữ liệu mới...")

    try:
        stores = process_done_files()

        if not stores:
            print("Không có dữ liệu mới để xử lý")
            return

        inserted_count = send_to_database(stores)

        if inserted_count > 0:
            print(
                f"Thành công: Đã thêm {inserted_count}/{len(stores)} bản ghi"
            )
        else:
            print("Không có bản ghi nào được thêm vào cơ sở dữ liệu")

    except Exception as error:
        print(f"{ERROR_PREFIX}Trong quá trình xử lý: {error}")


def main():
    """Khởi động dịch vụ ingestion và lập lịch chạy định kỳ."""
    if not DB_API_URL:
        print(
            f"{ERROR_PREFIX}DB_API_URL không được cấu hình. Kiểm tra biến môi trường."
        )
        return

    print(
        f"Dịch vụ ingestion bắt đầu - Kết nối tới {DB_API_URL}{API_ENDPOINT}"
    )

    schedule.every(CHECK_INTERVAL_SECONDS).seconds.do(job)
    print(
        f"Đã khởi động lịch chạy tự động (mỗi {CHECK_INTERVAL_SECONDS} giây)"
    )

    job()  # Chạy lần đầu ngay lập tức

    while True:
        schedule.run_pending()
        time.sleep(SCHEDULE_SLEEP_SECONDS)


if __name__ == "__main__":
    main()
