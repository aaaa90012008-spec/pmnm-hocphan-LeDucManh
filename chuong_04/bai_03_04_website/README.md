# Bài 3 và Bài 4 – Website 3 trang, thẻ món và phân trang

## Chạy
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Mở http://127.0.0.1:5001/

## URL kiểm tra
| URL | Mong đợi |
|---|---|
| `/` | Trang chủ Sông Hương |
| `/menu` | Trang 1, 3 món |
| `/menu?page=2` | Trang 2, 3 món |
| `/menu?page=3` | Trang 3, 1 món |
| `/menu?page=4` | 404 |
| `/menu?page=0` | 404 |
| `/menu?page=abc` | Trang 1 |
| `/contact` | Thông tin liên hệ |
| `/khong-co` | Trang 404 có navbar và footer |

## Jinja2
- `base.html`: template gốc, có block `styles` và `content`; tiêu đề nhận qua `page_title`.
- `extends`: các trang con kế thừa `base.html`.
- `include`: `base.html` nạp `_navbar.html`, `_footer.html`.
- `super()`: `menu.html` giữ CSS chung của block `styles`.
- `_macros.html`: macro `item_card(item)` và `pagination(page, pages, endpoint)`.
- Mỗi trang thực đơn hiển thị 3 món; trang hiện tại in đậm, không phải liên kết.
- `page=abc` được xem là trang 1; page nhỏ hơn 1 hoặc vượt số trang trả 404.

Ảnh món có thể đặt trong `static/images/` với tên ảnh tương ứng trong `data.py`. Nếu chưa có ảnh, phần ảnh sẽ ẩn và ứng dụng vẫn chạy.
