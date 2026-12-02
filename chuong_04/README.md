# CHƯƠNG 4 – TEMPLATE VỚI JINJA2

Có hai dự án độc lập:
- `bai_02_bang_thuc_don`: Bài 2, thực đơn 5 món.
- `bai_03_04_website`: Bài 3 và Bài 4, website 3 trang, include, macro và phân trang.

## Chạy từng bài
Mở PowerShell trong thư mục bài cần chạy:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```
Bài 2: http://127.0.0.1:5000/menu
Bài 3–4: http://127.0.0.1:5001/

Bài 2 giữ 5 món như slide Bài 2. Bài 3–4 sử dụng 7 món như slide Bài 3; Bài 4 phát triển tiếp website Bài 3.
