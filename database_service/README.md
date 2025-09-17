# database_service

## Giới thiệu

`database_service` là thành phần quản lý cơ sở dữ liệu MySQL cho toàn bộ hệ thống Foody Crawl. Thư mục này chủ yếu phục vụ việc khởi tạo, cấu hình và quản lý database (tạo bảng, seed dữ liệu mẫu nếu cần) thông qua Docker. Đây là nơi định nghĩa container MySQL, các script khởi tạo bảng, và các file cấu hình liên quan đến database.

---

## Cấu trúc thư mục

```
database_service/
│
├── Dockerfile                # Dockerfile để build image MySQL (nếu cần tuỳ chỉnh)
├── init_db/
│   ├── init.sql              # Script tạo database và các bảng cần thiết
│   └── ...                   # Các script SQL khác (seed data, migrate, ...)
```

---

## Cách sử dụng

### 1. Sử dụng với Docker Compose

Thông thường, bạn không cần chạy riêng lẻ `database_service` mà sẽ sử dụng thông qua file `docker-compose.yml` ở thư mục gốc dự án.

**Các bước:**

1. Đảm bảo Docker đã được cài đặt trên máy.
2. Ở thư mục gốc dự án, chạy lệnh:
    ```sh
    docker-compose up -d database_service
    ```
    hoặc để khởi động toàn bộ hệ thống (bao gồm cả database, backend, frontend...):
    ```sh
    docker-compose up -d
    ```

3. Docker Compose sẽ tự động:
    - Tạo container MySQL.
    - Mount thư mục `init_db/` vào container để tự động chạy các script SQL khi khởi tạo lần đầu.
    - Expose port (thường là 3306) để các service khác kết nối.

### 2. Tuỳ chỉnh cấu hình

- Nếu muốn thay đổi user, password, tên database... hãy sửa trong file `docker-compose.yml` hoặc các biến môi trường liên quan.
- Nếu muốn thay đổi cấu trúc bảng, hãy chỉnh sửa các file SQL trong `init_db/`.

---

## Cách hoạt động

- Khi container MySQL được khởi động lần đầu, tất cả các file `.sql` trong `init_db/` sẽ được thực thi tự động để tạo database, bảng, và dữ liệu mẫu.
- Các service khác (như `database_api_service`, `data_ingestion_service`, ...) sẽ kết nối tới database này thông qua các biến môi trường cấu hình (host, port, user, password, db name).

---

## Lưu ý

- Nếu đã từng khởi động container MySQL trước đó, các script trong `init_db/` sẽ **không được chạy lại** trừ khi bạn xoá volume dữ liệu cũ.
- Để reset database về trạng thái ban đầu, hãy xoá volume dữ liệu MySQL:
    ```sh
    docker-compose down -v
    docker-compose up -d
    ```
- Đảm bảo các thông tin kết nối database trong các service khác (API, ingestion, ...) phải trùng khớp với cấu hình MySQL ở đây.

---

## Ví dụ cấu hình kết nối

Các service khác sẽ kết nối tới database này với thông tin ví dụ như sau:
```
DB_HOST=database_service
DB_PORT=3306
DB_USER=root
DB_PASSWORD=yourpassword
DB_NAME=foody_db
```
Các thông tin này thường được định nghĩa trong file `.env` hoặc trực tiếp trong `docker-compose.yml`.

---

**Mọi thắc mắc vui lòng liên hệ nhóm phát triển hoặc xem thêm tài liệu trong source code.**