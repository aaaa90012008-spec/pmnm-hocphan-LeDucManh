# CHƯƠNG 5 – FORM VÀ XỬ LÝ DỮ LIỆU NGƯỜI DÙNG

Gồm 3 ứng dụng Flask độc lập theo nội dung slide:
1. `bai_01_may_tinh`: máy tính cơ bản.
2. `bai_02_tinh_diem`: tính điểm học phần.
3. `bai_03_bmi`: tính chỉ số BMI.

## Cách chạy
Mở PowerShell tại thư mục của từng bài, sau đó chạy:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Mỗi bài chạy trên cổng riêng:
- Bài 1: http://127.0.0.1:5001/
- Bài 2: http://127.0.0.1:5002/
- Bài 3: http://127.0.0.1:5003/

Mỗi ứng dụng dùng POST về chính URL hiện tại và giữ dữ liệu đã nhập sau khi gửi form.
