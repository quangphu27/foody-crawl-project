# Dịch vụ Gateway (API Gateway)

Dịch vụ này đóng vai trò là cổng kết nối (gateway) cho toàn bộ hệ thống, quản lý và điều hướng các yêu cầu API từ người dùng đến các dịch vụ nội bộ tương ứng.

## Chức năng chính

- Điều hướng các yêu cầu API đến đúng dịch vụ nội bộ
- Cung cấp một điểm truy cập thống nhất cho toàn bộ hệ thống
- Đơn giản hóa việc truy cập cho người dùng và các dịch vụ khác

## Cấu trúc thư mục

```
gateway/
├── nginx.conf        # Cấu hình Nginx cho việc điều hướng API
├── Dockerfile        # Cấu hình Docker
└── README.md         # Tài liệu hướng dẫn (file này)
```

## Điều hướng API

Dịch vụ gateway hiện hỗ trợ điều hướng đến các endpoint sau:

### Database API (database_api_service:8001)
- `/api/v1/stores` - Quản lý dữ liệu cửa hàng
- `/api/v1/cities` - Quản lý dữ liệu thành phố
- `/api/v1/categories` - Quản lý dữ liệu danh mục

### Crawling API (data_crawling_service:8000)
- `/api/crawl/` - Các endpoint liên quan đến việc thu thập dữ liệu

## Cách sử dụng

### Chạy với Docker

```bash
docker build -t gateway-service .
docker run -d --name gateway \
  -p 8080:8080 \
  --network foody-network \
  gateway-service
```

### Cấu hình mạng Docker

Để gateway có thể kết nối với các dịch vụ khác, tất cả các container nên được chạy trong cùng một mạng Docker:

```bash
docker network create foody-network
```

## Cách truy cập API

Sau khi khởi chạy, các API có thể được truy cập thông qua:

```
http://localhost:8080/api/v1/stores
http://localhost:8080/api/v1/cities
http://localhost:8080/api/v1/categories
http://localhost:8080/api/crawl/
```

## Mở rộng

Để thêm điều hướng mới cho một dịch vụ, chỉnh sửa file `nginx.conf` và thêm một block `location` mới:

```nginx
location /api/new-service/ {
    proxy_pass http://new_service:port/api/new-service/;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection 'upgrade';
    proxy_set_header Host $host;
    proxy_cache_bypass $http_upgrade;
}
``` 