import requests
import json
import time
import os
import shutil
from crawl_state import CrawlState
from socket_manager import manager

LANDING_ZONE = "/app/landing_zone"


def crawl(is_user=True):

    state = CrawlState()

    os.makedirs(LANDING_ZONE, exist_ok=True)
    shutil.rmtree(os.path.join(LANDING_ZONE, "cities"), ignore_errors=True)

    session = requests.Session()

    domain = "https://www.foody.vn/"
    url_refer_entertain = domain + "/entertain"

    headers = {
        "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/113.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json, text/plain, */*",
        "X-Requested-With": "XMLHttpRequest",
        "Referer": domain,
    }
    session.get(domain, headers=headers)

    if is_user:
        with open(
            "../utils/foody_cookies.json", "r", encoding="utf-8"
        ) as f:
            saved_cookies = json.load(f)
        session.cookies.update(saved_cookies)

    session.get(url_refer_entertain, headers=headers)

    # Tạo thư mục cities nếu chưa tồn tại
    os.makedirs(f"{LANDING_ZONE}/cities", exist_ok=True)

    # Biến để theo dõi vị trí tiếp tục
    start_city = 0
    start_category = 0
    start_page = 1

    with open(
        f"../utils/vietnam_locations.json", "r", encoding="utf-8"
    ) as f:
        vietnam_locations = json.load(f)

    for city_idx, city in enumerate(
        vietnam_locations[start_city:], start_city
    ):
        # Kiểm tra nếu cần dừng lại
        if state.should_stop():
            print("Crawl bị dừng.")
            return

        city_name = city.get("Name")
        city_url = city.get("UrlRewriteName")
        city_id = city.get("Id")

        with open("../utils/categories.json", "r", encoding="utf-8") as f:
            categories = json.load(f)

        # Xác định category bắt đầu
        category_start_idx = (
            start_category if city_idx == start_city else 0
        )

        for category_idx, category in enumerate(
            categories[category_start_idx:], category_start_idx
        ):
            # Kiểm tra nếu cần dừng lại
            if state.should_stop():
                print("Crawl bị dừng.")
                return

            category_id = category.get("id")
            category_value = category.get("value")
            category_name = category.get("name")
            # Cập nhật trạng thái hiện tại
            state.update_progress(city_name, category_name, 1)

            # Xác định trang bắt đầu
            page = (
                start_page
                if (
                    city_idx == start_city
                    and category_idx == start_category
                )
                else 1
            )
            start_page = 1  # Reset cho lần lặp tiếp theo

            # Tải dữ liệu đã có nếu đang tiếp tục từ trang > 1
            items = (
                load_existing_data(city_id, city_url, category_id)
                if page > 1
                else []
            )
            try:
                while True:
                    # Kiểm tra nếu cần dừng
                    if state.should_stop():
                        # Lưu dữ liệu đã thu thập trước khi dừng
                        save_current_data(
                            city_id,
                            city_url,
                            category_id,
                            items,
                            done=False,
                        )
                        manager.send_message(
                            json.dumps(
                                {
                                    "status": "success",
                                    "message": f"Crawl bị dừng.",
                                }
                            )
                        )
                        return

                    # Kiểm tra nếu tạm dừng
                    if state.should_pause():
                        # Lưu dữ liệu đã thu thập khi tạm dừng
                        save_current_data(
                            city_id,
                            city_url,
                            category_id,
                            items,
                            done=False,
                        )
                        manager.send_message(
                            json.dumps(
                                {
                                    "status": "success",
                                    "message": f"Crawl tạm dừng tại: City: {city_name}, Category: {category_name}, Page: {page}",
                                }
                            )
                        )
                        state.wait_if_paused()

                    url_get_restaurants = f"{domain}/{city_url}/{category_value}?ds=Restaurant&vt=row&st=1&c={category_id}&page={page}&provinceId={city_id}&categoryId={category_id}&append=true"
                    headers["Referer"] = (
                        f"{domain}/{city_url}/{category_value}?CategoryGroup=entertain&c={category_value}"
                    )

                    try:
                        response = session.get(
                            url_get_restaurants, headers=headers
                        )
                        data = response.json()
                        response_items = data.get("searchItems", [])

                        if len(response_items) == 0:
                            break

                        # print(f"Number Item: {len(response_items)} | Page: {page}| Category: {category_name}| City: {city_name}")
                        items.extend(response_items)

                        # Cập nhật trạng thái với trang mới
                        state.update_progress(
                            city_name, category_name, page
                        )

                        page += 1
                        manager.send_message(
                            json.dumps(
                                {
                                    "status": "success",
                                    "message": f"Number Item: {len(items)} | Page: {page}| Category: {category_name}| City: {city_name}",
                                }
                            )
                        )

                    except requests.exceptions.RequestException as e:
                        print(f"Lỗi kết nối xảy ra: {repr(e)}")
                        manager.send_message(
                            json.dumps(
                                {
                                    "status": "success",
                                    "message": f"Đã lưu {len(items)} items do gặp lỗi kết nối",
                                }
                            )
                        )
                        time.sleep(5)
                        continue

                # Lưu dữ liệu khi đã crawl xong danh mục này
                save_current_data(
                    city_id, city_url, category_id, items, done=True
                )
                manager.send_message(
                    json.dumps(
                        {
                            "status": "success",
                            "message": f"Đã hoàn thành và lưu {len(items)} items cho {city_url}/{category_name}",
                        }
                    )
                )

            except Exception as e:
                manager.send_message(
                    json.dumps(
                        {
                            "status": "error",
                            "message": f"Lỗi không xác định: {e}",
                        }
                    )
                )

    state.set_idle()
    manager.send_message(
        json.dumps({"status": "success", "message": "Crawl hoàn thành."})
    )


def save_current_data(city_id, city_url, category_id, items, done=False):
    try:
        if len(items) == 0:
            return

        # Loại bỏ các item có Id trùng nhau
        unique_items_dict = {}
        for item in items:
            item_id = item.get("Id")
            if item_id is not None:
                unique_items_dict[item_id] = item
        unique_items = list(unique_items_dict.values())

        os.makedirs(
            f"{LANDING_ZONE}/cities/{city_id}_{city_url}", exist_ok=True
        )
        file_path = f"{LANDING_ZONE}/cities/{city_id}_{city_url}/{category_id}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(unique_items, f, ensure_ascii=False, indent=2)

        if done:
            file_path = f"{LANDING_ZONE}/cities/{city_id}_{city_url}/{category_id}.done"
            with open(file_path, "w", encoding="utf-8") as f:
                pass

        manager.send_message(
            json.dumps(
                {
                    "status": "success",
                    "message": f"Đã lưu {len(unique_items)} items (lọc trùng từ {len(items)}) cho {city_url}/{category_id}",
                }
            )
        )
    except Exception as e:
        print(f"Lỗi khi lưu dữ liệu: {e}")


def load_existing_data(city_id, city_url, category_id):
    try:
        file_path = f"{LANDING_ZONE}/cities/{city_id}_{city_url}/{category_id}.json"
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        print(f"Lỗi khi đọc dữ liệu đã có: {e}")
        return []


if __name__ == "__main__":
    crawl(is_user=False)
