import json
import os
from typing import List, Dict, Any

# Cấu hình cho quá trình xử lý file
LANDING_ZONE = "/app/landing_zone"
CITY_BASE_PATH = f"{LANDING_ZONE}/cities"
JSON_EXTENSION = ".json"
DONE_EXTENSION = ".done"
PROCESSED_EXTENSION = ".processed"
ERROR_PREFIX = "Lỗi: "


def get_done_files() -> List[Dict[str, str]]:
    """Tìm tất cả các file JSON có file .done tương ứng."""
    result = []

    if not os.path.exists(CITY_BASE_PATH):
        return result

    for city_folder in os.listdir(CITY_BASE_PATH):
        city_path = os.path.join(CITY_BASE_PATH, city_folder)
        if not os.path.isdir(city_path):
            continue

        for filename in os.listdir(city_path):
            if not filename.endswith(DONE_EXTENSION):
                continue

            base_name = filename[: -len(DONE_EXTENSION)]
            json_path = os.path.join(city_path, base_name + JSON_EXTENSION)
            done_path = os.path.join(city_path, filename)

            if os.path.exists(json_path):
                result.append(
                    {
                        "city_folder": city_folder,
                        "json_file": base_name + JSON_EXTENSION,
                        "json_path": json_path,
                        "done_path": done_path,
                    }
                )

    return result

def extract_store_data(
    city_folder: str, json_filename: str
) -> Dict[str, Any]:
    """Đọc file JSON và trích xuất dữ liệu cửa hàng."""
    path = os.path.join(CITY_BASE_PATH, city_folder, json_filename)
    if not os.path.exists(path):
        print(f"Không tìm thấy file: {path}")
        return {"stores": [], "category_id": 0, "city_id": 0}

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except Exception as error:
        print(f"{ERROR_PREFIX}Đọc file {path}: {error}")
        return {"stores": [], "category_id": 0, "city_id": 0}

    try:
        city_id = int(city_folder.split("_")[0])
    except ValueError:
        city_id = 0

    try:
        category_id = int(json_filename.replace(JSON_EXTENSION, ""))
    except ValueError:
        category_id = 0

    stores = [
        store
        for item in data
        if (store := build_store(item, city_id, category_id)) is not None
    ]

    return {
        "stores": stores,
        "category_id": category_id,
        "city_id": city_id,
    }


def build_store(
    item: Dict[str, Any], city_id: int, category_id: int
) -> Dict[str, Any] | None:
    """Tạo thông tin cửa hàng từ item nếu hợp lệ."""
    try:
        return {
            "IdStore": item.get("Id"),
            "Name": item.get("Name", ""),
            "Address": item.get("Address", ""),
            "Phone": item.get("Phone", ""),
            "TotalReview": item.get("TotalReview", 0),
            "TotalView": item.get("TotalView", 0),
            "TotalCheckins": item.get("TotalCheckins", 0),
            "TotalFavourite": item.get("TotalFavourite", 0),
            "AvgRating": str(item.get("AvgRating", "0")),
            "Latitude": item.get("Latitude", 0),
            "Longitude": item.get("Longitude", 0),
            "PictureCount": item.get("PictureCount", 0),
            "Status": str(item.get("Status", "0")),
            "IDCity": city_id,
            "IDCate": category_id,
        }
    except Exception as error:
        print(f"{ERROR_PREFIX}Xử lý cửa hàng: {error}")
        return None


def process_done_files() -> List[Dict[str, Any]] | None:
    """Xử lý các file .done và trả về dữ liệu đã trích xuất."""
    all_stores = []
    processed_files = []

    for file_info in get_done_files():
        json_path = file_info["json_path"]
        done_path = file_info["done_path"]
        if not os.path.exists(json_path) or not os.path.exists(done_path):
            continue

        print(
            f"Đang xử lý {file_info['json_file']} trong {file_info['city_folder']}"
        )
        data = extract_store_data(
            file_info["city_folder"], file_info["json_file"]
        )

        if data["stores"]:
            all_stores.append(data)
            processed_files.append(done_path)
        else:
            print(
                f"⚠ Không có dữ liệu hợp lệ trong {file_info['json_file']}"
            )

    # Đổi tên các file .done thành .processed
    for path in processed_files:
        if os.path.exists(path):
            try:
                new_path = path.replace(
                    DONE_EXTENSION, PROCESSED_EXTENSION
                )
                os.rename(path, new_path)
                print(
                    f"→ {os.path.basename(path)} → {os.path.basename(new_path)}"
                )
            except Exception as error:
                print(f"{ERROR_PREFIX}Đổi tên {path}: {error}")

    total_files = len(get_done_files())
    print(f"Đã xử lý {len(processed_files)}/{total_files} file")
    return all_stores if all_stores else None
