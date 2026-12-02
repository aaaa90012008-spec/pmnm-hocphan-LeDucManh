# Bài 2 – Bảng thực đơn

Chạy:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Mở http://127.0.0.1:5000/menu

Có `loop.index`, filter `title`, custom filter `vnd`, class `het-hang`, thống kê giá trung bình/số món đang có và nhánh `MENU` rỗng.
Để kiểm tra danh sách rỗng, tạm đổi `MENU = []` trong `data.py`, tải lại trang; sau đó khôi phục 5 món.
