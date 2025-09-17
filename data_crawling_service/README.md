# Dịch vụ Thu thập dữ liệu Foody

Dịch vụ này được thiết kế để thu thập dữ liệu từ trang web Foody.vn, tập trung vào các danh mục giải trí như Karaoke, Billiards, Rạp chiếu phim, Sân khấu và Khu chơi Game tại các thành phố của Việt Nam.

## Mô tả

Hệ thống cung cấp một API để:
- Thu thập dữ liệu tự động theo lịch trình hàng ngày
- Thu thập dữ liệu theo yêu cầu người dùng
- Theo dõi trạng thái thu thập dữ liệu qua WebSocket
- Tạm dừng, tiếp tục hoặc dừng quá trình thu thập

## Cấu trúc thư mục

```
data_crawling_service/
├── src/                      # Mã nguồn chính
│   ├── main.py               # Điểm vào ứng dụng FastAPI
│   ├── crawl.py              # Logic thu thập dữ liệu từ Foody
│   ├── crawl_state.py        # Quản lý trạng thái thu thập
│   ├── socket_manager.py     # Quản lý kết nối WebSocket
│   └── login.py              # Xử lý đăng nhập Foody
├── utils/                    # Tệp cấu hình và dữ liệu hỗ trợ
│   ├── config.json           # Cấu hình thời gian thu thập tự động
│   ├── categories.json       # Danh sách các danh mục cần thu thập
│   ├── vietnam_locations.json # Danh sách các thành phố Việt Nam
│   └── foody_cookies.json    # Cookie đăng nhập Foody
├── Dockerfile                # Cấu hình Docker
└── requirements.txt          # Các thư viện phụ thuộc
```

## API Endpoints

### WebSocket
- `/api/crawl/ws/status`: Kết nối WebSocket để nhận cập nhật trạng thái thu thập dữ liệu

### HTTP
- `POST /api/crawl/crawlguest`: Bắt đầu thu thập dữ liệu không đăng nhập
- `POST /api/crawl/crawluser`: Bắt đầu thu thập dữ liệu có đăng nhập
- `POST /api/crawl/pause`: Tạm dừng quá trình thu thập
- `POST /api/crawl/resume`: Tiếp tục quá trình thu thập
- `POST /api/crawl/stop`: Dừng quá trình thu thập
- `GET /api/crawl/status`: Lấy trạng thái hiện tại
- `GET /api/crawl/schedule`: Lấy thông tin lịch trình thu thập tự động
- `POST /api/crawl/update-schedule-time`: Cập nhật thời gian thu thập tự động

## Cài đặt và chạy

### Sử dụng Docker

1. Xây dựng image Docker:
```bash
docker build -t foody-crawler .
```

2. Chạy container:
```bash
docker run -p 8000:8000 -v /path/to/landing_zone:/app/landing_zone foody-crawler
```

### Chạy trực tiếp

1. Cài đặt các thư viện phụ thuộc:
```bash
pip install -r requirements.txt
```

2. Chạy ứng dụng:
```bash
cd src
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Cấu hình

Bạn có thể thay đổi cấu hình trong các tệp:
- `utils/config.json`: Thời gian thu thập tự động hàng ngày
- `utils/categories.json`: Danh mục cần thu thập
- `utils/foody_cookies.json`: Cookie đăng nhập (tự động tạo sau khi chạy login.py)

## Dữ liệu thu thập

Dữ liệu thu thập được lưu trong thư mục `/app/landing_zone/cities/` với cấu trúc:
```
/app/landing_zone/cities/
├── {city_id}_{city_url}/
│   ├── {category_id}.json    # Dữ liệu thu thập
│   └── {category_id}.done    # Đánh dấu hoàn thành
``` 