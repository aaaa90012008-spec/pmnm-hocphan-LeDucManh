# Bài 13 – Context trong Flask Shell

## 1. Khởi chạy Flask Shell

```powershell
python -m flask --app chuong_03.bai_06.app:app shell
```

## 2. Thử truy cập Request Context

```python
from flask import request, url_for

request.path
```

Kết quả: `RuntimeError: Working outside of request context.`

## 3. Thử sử dụng url_for()

```python
url_for("about")
```

Kết quả: `RuntimeError: Unable to build URLs outside an active request...`

## 4. Sử dụng test_request_context()

```python
with app.test_request_context(
    "/search?q=flask&page=2",
    method="POST"
):
    print("Method:", request.method)
    print("Path:", request.path)
    print("Page:", request.args.get("page", type=int))
    print("URL about:", url_for("about"))
```

Kết quả:

```text
Method: POST
Path: /search
Page: 2
URL about: /about
```

## 5. Kết luận

Flask cần Request Context để truy cập thông tin của một HTTP request. Khi chạy Flask Shell thông thường, chưa có Request Context nên truy cập `request` có thể gây RuntimeError. Sử dụng `app.test_request_context()` giúp tạo request giả lập để kiểm thử các chức năng liên quan.