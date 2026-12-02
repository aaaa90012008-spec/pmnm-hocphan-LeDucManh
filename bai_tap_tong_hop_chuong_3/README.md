# BÀI TẬP TỔNG HỢP CHƯƠNG 3 – SỔ ĐIỂM LỚP HỌC

## 1. Giới thiệu

Xây dựng ứng dụng web Sổ điểm lớp học bằng Python và Flask.

Ứng dụng hỗ trợ:
- Hiển thị danh sách sinh viên và điểm trung bình.
- Lọc sinh viên theo lớp.
- Xem thông tin chi tiết và điểm từng học phần.
- Tìm kiếm sinh viên theo họ tên hoặc mã sinh viên.
- Xuất bảng điểm dưới dạng CSV.
- Cung cấp JSON API để đọc, thêm, cập nhật và xóa điểm.
- Xử lý lỗi HTTP 400, 404 và 405.

## 2. Công nghệ sử dụng

- Python 3.11
- Flask
- HTML, CSS
- JSON
- CSV
- Git và GitHub

## 3. Cấu trúc thư mục

```text
bai_tap_tong_hop_chuong_3/
│
├── .gitignore
├── requirements.txt
├── README.md
└── sodiem.py
```

## 4. Cài đặt và chạy chương trình

### Bước 1: Tạo môi trường ảo

```powershell
python -m venv .venv
```

### Bước 2: Kích hoạt môi trường ảo

```powershell
.\.venv\Scripts\Activate.ps1
```

### Bước 3: Cài đặt thư viện

```powershell
pip install -r requirements.txt
```

### Bước 4: Khởi chạy ứng dụng

```powershell
python -m flask --app sodiem run --debug --port 8000
```

Truy cập:

http://127.0.0.1:8000

## 5. Danh sách các route

Chạy lệnh:

```powershell
python -m flask --app sodiem routes
```

Các route của ứng dụng:

| Endpoint | Method | URL |
|---|---|---|
| home | GET | `/` |
| student_list | GET | `/students` |
| student_detail | GET | `/students/<mssv>` |
| short_student | GET | `/sv/<mssv>` |
| export_scores | GET | `/students/<mssv>/export` |
| search | GET | `/search` |
| api_students | GET | `/api/students` |
| api_student_detail | GET | `/api/students/<mssv>` |
| api_student_score | GET, PUT, DELETE | `/api/students/<mssv>/scores/<course>` |
| static | GET | `/static/<path:filename>` |

## 6. Kiểm thử chức năng

### 6.1. Chuyển hướng sinh viên

```powershell
curl.exe -i http://127.0.0.1:8000/sv/23T1020001
```

Kết quả: HTTP 301 Moved Permanently.

Header Location trỏ đến `/students/23T1020001`.

### 6.2. Xuất bảng điểm CSV

```powershell
curl.exe -i http://127.0.0.1:8000/students/23T1020001/export
```

Kết quả mong đợi: HTTP 200 OK.

File CSV chứa mã học phần và điểm tương ứng.

### 6.3. API đọc danh sách sinh viên

```powershell
curl.exe http://127.0.0.1:8000/api/students
```

### 6.4. API lọc theo lớp

```powershell
curl.exe "http://127.0.0.1:8000/api/students?lop=k47a"
```

### 6.5. API lọc theo điểm trung bình

```powershell
curl.exe "http://127.0.0.1:8000/api/students?min_avg=7"
```

### 6.6. Kết hợp điều kiện lọc

```powershell
curl.exe "http://127.0.0.1:8000/api/students?lop=k47a&min_avg=7"
```

### 6.7. Kiểm tra tham số không hợp lệ

```powershell
curl.exe -i "http://127.0.0.1:8000/api/students?min_avg=abc"
```

Kết quả: HTTP 400 Bad Request.

### 6.8. Kiểm tra sinh viên không tồn tại

```powershell
curl.exe -i http://127.0.0.1:8000/api/students/999
```

Kết quả: HTTP 404 Not Found.

### 6.9. Thêm điểm học phần

```powershell
curl.exe -i -X PUT "http://127.0.0.1:8000/api/students/23T1020005/scores/WEB?score=9"
```

Kết quả: HTTP 201 Created.

Header Location trỏ đến tài nguyên điểm vừa tạo.

### 6.10. Cập nhật điểm học phần

```powershell
curl.exe -i -X PUT "http://127.0.0.1:8000/api/students/23T1020005/scores/WEB?score=7.5"
```

Kết quả: HTTP 200 OK.

### 6.11. Kiểm tra điểm không hợp lệ

```powershell
curl.exe -i -X PUT "http://127.0.0.1:8000/api/students/23T1020005/scores/WEB?score=11"
```

Kết quả: HTTP 400 Bad Request.

### 6.12. Xóa điểm học phần

```powershell
curl.exe -i -X DELETE http://127.0.0.1:8000/api/students/23T1020005/scores/WEB
```

Kết quả: HTTP 204 No Content.

### 6.13. Kiểm tra phương thức không được hỗ trợ

```powershell
curl.exe -i -X POST http://127.0.0.1:8000/api/students/23T1020005/scores/WEB
```

Kết quả: HTTP 405 Method Not Allowed.

## 7. Xử lý lỗi

Ứng dụng sử dụng các error handler chung cho ba mã lỗi:

| Mã lỗi | Tiêu đề |
|---|---|
| 400 | Dữ liệu không hợp lệ |
| 404 | Không tìm thấy |
| 405 | Phương thức không được hỗ trợ |

Đối với URL bắt đầu bằng `/api/`, ứng dụng trả lỗi dưới dạng JSON với hai trường `error` và `detail`.

Đối với các URL web thông thường, ứng dụng hiển thị trang lỗi HTML thông qua hàm `layout()`.

## 8. Câu hỏi và giải thích

### Câu 1. Vì sao Câu 4 sử dụng 301 còn Câu 8 trả về 201 kèm Location?

Câu 4 sử dụng mã 301 Moved Permanently để thông báo rằng đường dẫn cũ `/sv/<mssv>` đã được chuyển hướng vĩnh viễn sang đường dẫn chi tiết `/students/<mssv>`.

Câu 8 sử dụng mã 201 Created khi thêm mới điểm cho một học phần. Header Location chỉ đến tài nguyên điểm vừa được tạo để client có thể truy cập tài nguyên đó.

### Câu 2. Thêm điểm cho sinh viên 23T1020005 rồi khởi động lại server, điểm đó còn không? Vì sao?

Không. Dữ liệu sinh viên và điểm được lưu trong biến `STUDENTS` trong bộ nhớ chương trình. Khi khởi động lại server, Python tạo lại dữ liệu ban đầu từ mã nguồn nên điểm được thêm trong quá trình chạy trước đó không còn.

Muốn dữ liệu tồn tại sau khi khởi động lại cần lưu vào cơ sở dữ liệu hoặc một tệp dữ liệu bên ngoài.

## 9. Kết luận

Bài tập đã thực hành xây dựng ứng dụng Flask với route, URL động, `url_for`, request, redirect, JSON API, xử lý lỗi HTTP, xuất CSV và kiểm thử bằng curl.

Ứng dụng giúp củng cố kiến thức về xây dựng web backend và quản lý dữ liệu bằng Flask.