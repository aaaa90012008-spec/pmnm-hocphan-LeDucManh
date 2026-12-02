from flask import jsonify, request
from flask import redirect, url_for, abort
from datetime import datetime
import random

from flask import Flask, request, jsonify, abort

app = Flask(__name__)

# Hiển thị tiếng Việt có dấu trong JSON
app.json.ensure_ascii = False

WEEKDAYS_VI = [
    "Thứ Hai",
    "Thứ Ba",
    "Thứ Tư",
    "Thứ Năm",
    "Thứ Sáu",
    "Thứ Bảy",
    "Chủ Nhật",
]


@app.get("/api/time")
def get_time():
    now = datetime.now().astimezone()

    return jsonify({
        "iso": now.isoformat(timespec="seconds"),
        "date": now.strftime("%d/%m/%Y"),
        "time": now.strftime("%H:%M:%S"),
        "weekday": WEEKDAYS_VI[now.weekday()],
    })


def get_int_param(name, default):
    value = request.args.get(name)

    if value is None:
        return default

    try:
        return int(value)
    except ValueError:
        abort(400, description=f"Tham số {name} phải là số nguyên.")


@app.get("/api/random")
def get_random():
    min_value = get_int_param("min", 1)
    max_value = get_int_param("max", 100)
    count = get_int_param("count", 1)

    if min_value > max_value:
        abort(
            400,
            description="Giá trị min phải nhỏ hơn hoặc bằng max."
        )

    if not 1 <= count <= 100:
        abort(
            400,
            description="count phải nằm trong khoảng từ 1 đến 100."
        )

    numbers = [
        random.randint(min_value, max_value)
        for _ in range(count)
    ]

    return jsonify({
        "min": min_value,
        "max": max_value,
        "count": count,
        "numbers": numbers,
    })


@app.errorhandler(400)
def handle_bad_request(error):
    return jsonify({
        "error": error.description
    }), 400


if __name__ == "__main__":
    app.run(debug=True, port=8007)
# BÀI 11 - RÚT GỌN LINK
# ==========================================

LINKS = {
    "flask": "https://flask.palletsprojects.com/",
    "python": "https://www.python.org/",
    "github": "https://github.com/",
    "osi": "https://opensource.org/"
}


# Chuyển hướng theo mã rút gọn
@app.route("/go/<code>")
def go(code):
    code = code.lower()

    if code not in LINKS:
        abort(404)

    return redirect(LINKS[code], code=302)


# Danh sách tất cả liên kết
@app.route("/links")
def links_page():
    html = """
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <title>Danh sách liên kết</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f1f5f9;
                padding: 40px;
            }
            .container {
                max-width: 700px;
                margin: auto;
                background: white;
                padding: 30px;
                border-radius: 15px;
            }
            h1 { color: #2563eb; }
            li { margin: 18px 0; }
            a {
                color: #2563eb;
                text-decoration: none;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Danh sách liên kết rút gọn</h1>
            <ul>
    """

    for code, target in LINKS.items():
        short_url = url_for("go", code=code)
        html += f"""
            <li>
                <strong>{code.upper()}</strong>:
                <a href="{short_url}">{short_url}</a>
                <br>
                <small>{target}</small>
            </li>
        """

    html += """
            </ul>
        </div>
    </body>
    </html>
    """

    return html


# Trang lỗi 404 tùy biến
@app.errorhandler(404)
def page_not_found(error):
    return """
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <title>404 - Không tìm thấy</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                text-align: center;
                padding: 80px 20px;
                background: #f1f5f9;
            }
            h1 { color: #dc2626; font-size: 60px; }
            a {
                display: inline-block;
                padding: 12px 24px;
                background: #2563eb;
                color: white;
                text-decoration: none;
                border-radius: 8px;
            }
        </style>
    </head>
    <body>
        <h1>404</h1>
        <h2>Không tìm thấy liên kết!</h2>
        <p>Mã rút gọn không tồn tại trong hệ thống.</p>
        <a href="/links">Quay lại danh sách liên kết</a>
    </body>
    </html>
    """, 404

# ==========================================
# BÀI 12 - MỘT URL, NHIỀU PHƯƠNG THỨC
# ==========================================

# Biến toàn cục lưu giá trị bộ đếm
counter = 0


@app.route("/counter", methods=["GET", "POST", "DELETE"])
def counter_api():
    global counter

    # GET: Xem giá trị bộ đếm
    if request.method == "GET":
        return jsonify({
            "counter": counter
        })

    # POST: Tăng giá trị bộ đếm
    elif request.method == "POST":
        step = request.args.get("step", default=1, type=int)

        if step is None or step < 1:
            return jsonify({
                "error": "step phải là số nguyên dương"
            }), 400

        counter += step

        return jsonify({
            "counter": counter,
            "message": f"Đã tăng {step}"
        })

    # DELETE: Đặt lại bộ đếm về 0
    elif request.method == "DELETE":
        counter = 0
        return "", 204
