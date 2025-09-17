# database_api_service

## Giới thiệu

`database_api_service` là một service API xây dựng bằng [FastAPI](https://fastapi.tiangolo.com/) dùng để truy xuất, thêm, tìm kiếm và quản lý dữ liệu cửa hàng (store), thành phố (city), danh mục (category) trong hệ thống Foody Crawl. Service này kết nối trực tiếp với cơ sở dữ liệu MySQL và cung cấp các endpoint RESTful cho các dịch vụ khác hoặc frontend sử dụng.

---

## Cấu trúc thư mục

```
database_api_service/
│
├── Dockerfile                # Dockerfile để build image API
├── main.py                   # File khởi động FastAPI app
├── requirements.txt          # Thư viện Python cần thiết
├── .env.example              # File mẫu cấu hình môi trường
│
├── api/
│   ├── api_v1/
│   │   ├── main.py           # Định nghĩa router API v1
│   │   └── endpoints/
│   │       ├── store.py      # Endpoint cho store
│   │       ├── city.py       # Endpoint cho city
│   │       └── category.py   # Endpoint cho category
│   └── __init__.py
│
├── core/
│   ├── config.py             # Cấu hình, đọc biến môi trường
│   └── db.py                 # Kết nối DB, session
│
├── crud/                     # Các hàm thao tác DB
├── schemas/                  # Định nghĩa schema (Pydantic models, SQLModel)
└── ...
```

---

## Cài đặt & Khởi động

### 1. Cài đặt thư viện Python

**Yêu cầu:** Python 3.9+

```sh
cd database_api_service
pip install -r requirements.txt
```

### 2. Cấu hình kết nối Database

- Tạo file `.env` nếu chạy bằng uvicorn hoặc docker run, bạn cần tạo file .env trong thư mục `database_api_service` với nội dung ví dụ:
  ```
  DB_HOST=localhost
  DB_PORT=3306
  DB_USER=root
  DB_PASSWORD=yourpassword
  DB_NAME=foody_db
  ```
- Hoặc chỉnh sửa trực tiếp trong `core/config.py` nếu không dùng `.env`.
- Đảm bảo MySQL đã chạy và có database phù hợp với các bảng cần thiết.

### 3. Khởi động service

**Chạy trực tiếp bằng Python:**
```sh
uvicorn main:app --reload --port 8001
```
Hoặc:
```sh
python main.py
```

**Chạy bằng Docker:**
```sh
docker build -t database_api_service .
docker run -p 8001:8001 --env-file .env database_api_service
```
- Không cần tạo file `.env` nếu chạy bằng docker compose
**Chạy bằng Docker Compose:**
```sh
docker-compose up --build
```
---

## Các endpoint chính

Sau khi chạy, truy cập tài liệu API tại:  
[http://localhost:8001/docs](http://localhost:8001/docs)

### 1. Store (Cửa hàng)
- `GET /api/v1/stores` — Lấy danh sách cửa hàng (có phân trang)
- `GET /api/v1/stores/search` — Tìm kiếm cửa hàng theo tên, thành phố, danh mục
- `GET /api/v1/stores/{store_id}` — Lấy chi tiết một cửa hàng
- `POST /api/v1/stores` — Thêm mới một cửa hàng
- `POST /api/v1/stores/sync` — Đồng bộ nhiều cửa hàng (dùng cho ingestion)

**Ví dụ sử dụng:**
```sh
curl "http://localhost:8001/api/v1/stores/search?name=Highlands&page=1&size=10"
```

### 2. City (Thành phố)
- `GET /api/v1/cities` — Lấy danh sách thành phố (có phân trang)
- `GET /api/v1/cities/{city_id}` — Lấy chi tiết một thành phố

### 3. Category (Danh mục)
- `GET /api/v1/categories` — Lấy danh sách danh mục (có phân trang)
- `GET /api/v1/categories/{category_id}` — Lấy chi tiết một danh mục

### 4. Health check
- `GET /health` — Kiểm tra trạng thái service

---

## Luồng hoạt động

1. **Nhận dữ liệu từ các service khác (ví dụ: ingestion) qua endpoint `/api/v1/stores/sync` để insert vào database.**
2. **Cung cấp API cho frontend hoặc các service khác truy vấn, tìm kiếm, phân trang dữ liệu store, city, category.**
3. **Đảm bảo bảo mật và phân quyền nếu triển khai thực tế (hiện tại CORS mở cho mọi origin để thuận tiện phát triển).**

---

## Ví dụ luồng dữ liệu

- Service ingestion sẽ gửi dữ liệu dạng JSON lên endpoint `/api/v1/stores/sync`.
- Service này sẽ kiểm tra, insert/update dữ liệu vào MySQL.
- Frontend hoặc các service khác có thể truy vấn dữ liệu qua các endpoint `/api/v1/stores`, `/api/v1/cities`, `/api/v1/categories`.

---

## Một số lưu ý

- Đảm bảo database MySQL đã khởi tạo và có bảng phù hợp với schema (tham khảo file `schemas/models.py`).
- Nếu thay đổi cấu trúc bảng, cần cập nhật lại các file trong `schemas/` và `crud/`.
- Có thể mở rộng thêm các endpoint hoặc chức năng khác theo nhu cầu.
- Nếu gặp lỗi kết nối database, kiểm tra lại thông tin trong `.env` hoặc cấu hình MySQL.
- Để kiểm tra nhanh trạng thái service, dùng endpoint `/health`.

---

## Debug & Câu hỏi thường gặp

- **Lỗi kết nối DB:** Kiểm tra lại thông tin trong `.env` và đảm bảo MySQL đang chạy, đúng port, đúng user/password.
- **Không thấy dữ liệu:** Kiểm tra lại bảng trong MySQL đã có dữ liệu chưa, hoặc thử gửi request POST để thêm dữ liệu mẫu.
- **Muốn reset database:** Xoá volume dữ liệu MySQL (nếu dùng Docker) hoặc xoá thủ công các bảng.

---

## Đóng góp & phát triển

- Fork và tạo pull request nếu muốn đóng góp code.
- Báo lỗi hoặc đề xuất tính năng mới qua GitHub Issues.

---

**Mọi thắc mắc vui lòng liên hệ nhóm mình hoặc xem thêm tài liệu trong source code.**