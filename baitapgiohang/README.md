# Nhà sách Sông Hương – Bài tập tổng hợp Chương 5–6

Ứng dụng Flask bán sách trực tuyến và trang quản trị, bám theo PDF bài tập: giỏ hàng bằng Session, biểu mẫu Flask-WTF/CSRF, SQLAlchemy, quản lý sách/danh mục/đơn hàng, Jinja2 và Bootstrap.

## 1. Yêu cầu
- Python 3.11+
- pip
- Windows PowerShell hoặc terminal tương đương
- Có Internet khi mở giao diện lần đầu để tải Bootstrap 5.3.3 từ CDN.

## 2. Cài đặt trên Windows PowerShell
```powershell
cd C:\Users\<TEN_NGUOI_DUNG>\opensource-course
# Nếu giải nén thư mục dự án tại đây:
cd nha_sach_song_huong_chuong_6
py -3.11 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Chạy ứng dụng
```powershell
python app.py
```
Mở trình duyệt tại http://127.0.0.1:5000

Ứng dụng tự tạo SQLite database trong `instance/bookstore.db` và nạp 6 sách mẫu ở lần chạy đầu.

## 4. Tài khoản quản trị
Bài tập không yêu cầu chức năng đăng nhập/quản lý tài khoản; trang quản trị mở tại `/admin`. Chỉ chạy trong môi trường học tập/local, không triển khai công khai khi chưa bổ sung xác thực và phân quyền.

## 5. Chức năng chính
### Trang bán hàng
- `/books`: tìm theo tên/tác giả, lọc danh mục.
- `/books/<id>`: chi tiết sách và thêm số lượng vào giỏ.
- `/cart`: xem, cập nhật, xoá một sách hoặc xoá toàn bộ giỏ.
- `/checkout`: Flask-WTF, CSRF, kiểm tra họ tên, số điện thoại, email, địa chỉ; phí giao hàng 20.000đ, miễn phí từ 200.000đ.
- `/orders/<id>`: xác nhận đặt hàng.
- Khi đặt hàng, kiểm tra tồn kho lại, lưu đơn và giá tại thời điểm đặt, trừ tồn kho, xoá session giỏ hàng.

### Trang quản trị
- `/admin`: số sách, đơn chờ xác nhận, doanh thu tháng, sách tồn kho thấp, 5 đơn mới nhất.
- `/admin/books`: tìm kiếm, lọc, phân trang 5 sách/trang; thêm/sửa/xoá; upload ảnh JPG/PNG/WEBP tối đa 2 MB.
- `/admin/categories`: thêm/sửa/xoá; không xoá danh mục còn sách.
- `/admin/orders`: lọc trạng thái, tìm theo mã/tên/số điện thoại, phân trang 10 đơn/trang.
- `/admin/orders/<id>`: xem chi tiết, lịch sử; trạng thái hợp lệ; huỷ đơn hoàn lại tồn kho.

## 6. Dữ liệu và cấu trúc
- `models.py`: Category, Book, Order, OrderItem, OrderHistory.
- `forms.py`: CheckoutForm, BookForm, CategoryForm, StatusForm.
- `seed.py`: dữ liệu minh hoạ.
- `extensions.py`: SQLAlchemy, CSRFProtect, Flask-Migrate.
- `app.py`: routes và nghiệp vụ.
- `templates/`: giao diện Jinja2.
- `static/`: CSS, JavaScript, ảnh upload.
- `instance/bookstore.db`: SQLite được tạo tự động.

## 7. Migration (tuỳ chọn)
Đã khai báo Flask-Migrate:
```powershell
flask --app app db init
flask --app app db migrate -m "initial"
flask --app app db upgrade
```
Lưu ý ứng dụng khởi tạo bảng tự động bằng `db.create_all()` cho lần chạy học tập đầu tiên. Khi dùng migration lâu dài, nên bỏ `db.create_all()` sau khi đã tạo migration.

## 8. Lưu ý
- Đây là sản phẩm học tập local, chưa có đăng nhập admin, thanh toán trực tuyến hoặc gửi email.
- Giá sản phẩm luôn đọc từ cơ sở dữ liệu trong giỏ; đơn hàng lưu snapshot `unit_price`.
- Session dùng cookie ký bằng SECRET_KEY; đổi SECRET_KEY trong môi trường triển khai.


## Chạy dự án trên Windows (PowerShell)

Giải nén để có cấu trúc `baitapgiohang/app.py` (không chạy từ thư mục cha). Mở Terminal tại thư mục chứa `app.py`, sau đó chạy:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Mở `http://127.0.0.1:5000/books`. Nếu dùng môi trường ảo ở thư mục cha `opensource-course`, có thể kích hoạt môi trường đó trước rồi `cd` vào thư mục dự án; vẫn phải chạy lệnh từ thư mục có `app.py`.

**CSRF:** Tất cả form POST HTML thường đều gửi `csrf_token` bằng input hidden; form Flask-WTF dùng `form.hidden_tag()`. Không tắt CSRF protection.
