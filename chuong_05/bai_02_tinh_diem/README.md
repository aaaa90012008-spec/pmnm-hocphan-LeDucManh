# Bài 2 – Tính điểm học phần

Chạy `python app.py`, mở http://127.0.0.1:5002/.

Công thức: CC × 10% + GK × 30% + CK × 60%, làm tròn 1 chữ số.
Xếp loại: A ≥ 8,5; B ≥ 7,0; C ≥ 5,5; D ≥ 4,0; còn lại F.
Nếu điểm CK < 1 thì xếp F (điểm liệt), bất kể điểm tổng.

Kiểm tra theo slide:
- 10, 8, 9 → 8.8 – A.
- 9, 8, 7.5 → 7.8 – B.
- 8, 7, 6 → 6.5 – C.
- 5, 4, 3 → 3.5 – F.
- 10, 10, 0.5 → 4.3 – F (điểm thi dưới 1).
- 11 ở CC → lỗi CC; `abc` ở CC → lỗi CC; bỏ trống cả ba → lỗi cả ba.
