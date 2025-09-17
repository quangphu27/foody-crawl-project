# Dịch vụ Nhập Dữ liệu (Data Ingestion Service)

Dịch vụ này có nhiệm vụ thu thập và xử lý dữ liệu từ các file JSON được tạo ra bởi hệ thống crawler, sau đó gửi dữ liệu đã xử lý đến API cơ sở dữ liệu.

## Chức năng chính

- Kiểm tra và xử lý các file `.done` trong thư mục landing zone
- Trích xuất dữ liệu cửa hàng từ các file JSON tương ứng
- Chuyển đổi dữ liệu thành định dạng phù hợp
- Gửi dữ liệu đến API cơ sở dữ liệu
- Đánh dấu các file đã xử lý bằng cách đổi tên từ `.done` thành `.processed`

## Cấu trúc thư mục

```
data_ingestion_service/
├── src/
│   ├── main.py           # Điểm khởi chạy chính của dịch vụ
│   ├── ingest_data.py    # Xử lý dữ liệu từ các file
│   └── __init__.py
├── Dockerfile            # Cấu hình Docker
├── requirements.txt      # Các thư viện phụ thuộc
└── README.md             # Tài liệu hướng dẫn (file này)
```

## Các thư viện sử dụng

- schedule: Lập lịch chạy tự động
- requests: Gửi dữ liệu đến API
- pandas: Xử lý dữ liệu
- python-dotenv: Quản lý biến môi trường

## Cách sử dụng

### Biến môi trường

Tạo file `.env` với nội dung:

```
DB_API_URL=http://database-api:8000
```

### Chạy với Docker

```bash
docker build -t data-ingestion-service .
docker run -d --name data-ingestion \
  -v /path/to/landing_zone:/app/landing_zone \
  --env-file .env \
  data-ingestion-service
```

### Cấu trúc thư mục landing zone

```
landing_zone/
└── cities/
    ├── 217_ho-chi-minh/
    │   ├── 123.json         # Dữ liệu cửa hàng theo danh mục
    │   ├── 123.done         # Đánh dấu file đã sẵn sàng để xử lý
    │   ├── 456.json
    │   └── 456.done
    └── 218_ha-noi/
        ├── 789.json
        └── 789.done
```

## Quy trình hoạt động

1. Dịch vụ chạy mỗi 10 giây để kiểm tra các file mới
2. Tìm tất cả các file `.done` trong thư mục landing zone
3. Đọc và xử lý dữ liệu từ các file JSON tương ứng
4. Gửi dữ liệu đã xử lý đến API cơ sở dữ liệu
5. Đổi tên các file `.done` thành `.processed` để đánh dấu đã xử lý 