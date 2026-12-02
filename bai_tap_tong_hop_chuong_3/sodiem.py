import math
from flask import (
    Flask, request, jsonify, abort, redirect,
    url_for, make_response
)
from markupsafe import escape

app = Flask(__name__)
app.json.ensure_ascii = False


# =========================================================
# PHẦN 0: DỮ LIỆU MẪU
# =========================================================

STUDENTS = {
    "23T1020001": {
        "name": "Nguyễn Văn An",
        "lop": "K47A",
        "scores": {"PMMNM": 8.5, "CSDL": 7.0, "MMT": 9.0}
    },
    "23T1020002": {
        "name": "Trần Thị Bình",
        "lop": "K47A",
        "scores": {"PMMNM": 6.0, "CSDL": 5.5, "MMT": 7.0}
    },
    "23T1020003": {
        "name": "Lê Hoàng Cường",
        "lop": "K47B",
        "scores": {"PMMNM": 9.5, "CSDL": 9.0}
    },
    "23T1020004": {
        "name": "Phạm Minh Dũng",
        "lop": "K47B",
        "scores": {"PMMNM": 4.0, "CSDL": 3.5, "MMT": 5.0}
    },
    "23T1020005": {
        "name": "Hoàng Thu Hà",
        "lop": "K47A",
        "scores": {}
    },
    "23T1020006": {
        "name": "Võ Quốc Khánh",
        "lop": "K47C",
        "scores": {"PMMNM": 7.5, "MMT": 8.0}
    }
}


def average(scores):
    if not scores:
        return None
    return round(sum(scores.values()) / len(scores), 2)


def rank(avg):
    if avg is None:
        return "Chưa có điểm"
    if avg >= 8.5:
        return "Giỏi"
    if avg >= 7.0:
        return "Khá"
    if avg >= 5.0:
        return "Trung bình"
    return "Yếu"


def student_summary(mssv):
    student = STUDENTS[mssv]
    avg = average(student["scores"])

    return {
        "mssv": mssv,
        "name": student["name"],
        "lop": student["lop"],
        "scores": student["scores"],
        "average": avg,
        "rank": rank(avg)
    }


# =========================================================
# KHUNG HTML CHUNG
# =========================================================

def layout(title, body):
    safe_title = escape(title)

    return f"""
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>{safe_title} - Sổ điểm</title>
        <style>
            * {{ box-sizing: border-box; }}
            body {{
                font-family: Arial, sans-serif;
                max-width: 1100px;
                margin: 30px auto;
                padding: 0 20px;
                background: #f4f7fb;
                color: #243047;
            }}
            header {{
                background: #173f7a;
                color: white;
                padding: 25px;
                border-radius: 12px;
            }}
            nav {{ margin-top: 18px; }}
            nav a {{
                color: white;
                margin-right: 20px;
                text-decoration: none;
                font-weight: bold;
            }}
            nav a:hover {{ text-decoration: underline; }}
            main {{
                background: white;
                padding: 25px;
                margin-top: 20px;
                border-radius: 12px;
                min-height: 250px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }}
            th, td {{
                padding: 12px;
                border: 1px solid #ddd;
                text-align: left;
            }}
            th {{ background: #eaf1fb; }}
            a {{ color: #2563eb; }}
            input, select, button {{
                padding: 9px;
                margin: 5px;
            }}
            .card {{
                display: inline-block;
                background: #eaf1fb;
                padding: 20px;
                margin: 10px;
                border-radius: 10px;
                min-width: 180px;
            }}
            .card strong {{
                display: block;
                font-size: 28px;
                color: #173f7a;
            }}
            .active {{
                font-weight: bold;
                color: #173f7a;
            }}
            footer {{
                text-align: center;
                color: #64748b;
                padding: 20px;
            }}
        </style>
    </head>
    <body>
        <header>
            <h1>SỔ ĐIỂM LỚP HỌC</h1>
            <p>Hệ thống quản lý điểm sinh viên</p>
            <nav>
                <a href="{url_for('home')}">Trang chủ</a>
                <a href="{url_for('student_list')}">Sinh viên</a>
                <a href="{url_for('search')}">Tìm kiếm sinh viên</a>
            </nav>
        </header>
        <main>{body}</main>
        <footer>Học phần Phần mềm mã nguồn mở · Chương 3</footer>
    </body>
    </html>
    """


# =========================================================
# CÂU 1: TRANG CHỦ
# =========================================================

@app.route("/")
def home():
    total_students = len(STUDENTS)
    total_classes = len(set(
        student["lop"] for student in STUDENTS.values()
    ))

    body = f"""
        <h2>Trang chủ</h2>
        <p>Chào mừng đến với hệ thống quản lý điểm sinh viên.</p>

        <div class="card">
            <span>Tổng số sinh viên</span>
            <strong>{total_students}</strong>
        </div>

        <div class="card">
            <span>Số lớp</span>
            <strong>{total_classes}</strong>
        </div>

        <p>
            <a href="{url_for('student_list')}">Xem danh sách sinh viên</a>
        </p>
        <p>
            <a href="{url_for('api_students')}">Xem API sinh viên</a>
        </p>
    """

    return layout("Trang chủ", body)


# =========================================================
# CÂU 2: DANH SÁCH VÀ LỌC SINH VIÊN
# =========================================================

@app.route("/students")
def student_list():
    lop = request.args.get("lop", "").strip()

    classes = sorted(set(
        student["lop"] for student in STUDENTS.values()
    ))

    filtered_students = []

    for mssv, student in STUDENTS.items():
        if lop and student["lop"].casefold() != lop.casefold():
            continue

        filtered_students.append(student_summary(mssv))

    filter_links = [
        f'<a href="{url_for("student_list")}">Tất cả</a>'
    ]

    for class_name in classes:
        filter_links.append(
            f'<a href="{url_for("student_list", lop=class_name)}">'
            f'{escape(class_name)}</a>'
        )

    body = f"""
        <h2>Danh sách sinh viên</h2>
        <p>Lọc theo lớp: {" | ".join(filter_links)}</p>
    """

    if not filtered_students:
        body += "<p>Không có sinh viên phù hợp.</p>"
    else:
        body += """
            <table>
                <tr>
                    <th>MSSV</th>
                    <th>Họ tên</th>
                    <th>Lớp</th>
                    <th>Điểm TB</th>
                    <th>Xếp loại</th>
                </tr>
        """

        for student in filtered_students:
            mssv = escape(student["mssv"])
            name = escape(student["name"])
            class_name = escape(student["lop"])

            avg = (
                escape(str(student["average"]))
                if student["average"] is not None
                else "—"
            )

            student_rank = escape(student["rank"])

            detail_url = url_for(
                "student_detail",
                mssv=student["mssv"]
            )

            body += f"""
                <tr>
                    <td><a href="{detail_url}">{mssv}</a></td>
                    <td>{name}</td>
                    <td>{class_name}</td>
                    <td>{avg}</td>
                    <td>{student_rank}</td>
                </tr>
            """

        body += "</table>"

    return layout("Danh sách sinh viên", body)


# =========================================================
# CÂU 3: CHI TIẾT SINH VIÊN
# =========================================================

@app.route("/students/<mssv>")
def student_detail(mssv):
    if mssv not in STUDENTS:
        abort(
            404,
            description=f"Không có sinh viên với MSSV = {mssv}."
        )

    student = student_summary(mssv)

    safe_mssv = escape(student["mssv"])
    safe_name = escape(student["name"])
    safe_class = escape(student["lop"])
    safe_rank = escape(student["rank"])

    avg = (
        escape(str(student["average"]))
        if student["average"] is not None
        else "Chưa có điểm"
    )

    class_url = url_for(
        "student_list",
        lop=student["lop"]
    )

    export_url = url_for(
        "export_scores",
        mssv=mssv
    )

    short_url = url_for(
        "short_student",
        mssv=mssv
    )

    body = f"""
        <h2>Thông tin sinh viên</h2>

        <p><strong>Họ tên:</strong> {safe_name}</p>
        <p><strong>MSSV:</strong> {safe_mssv}</p>
        <p><strong>Lớp:</strong>
            <a href="{class_url}">{safe_class}</a>
        </p>
        <p><strong>Điểm trung bình:</strong> {avg}</p>
        <p><strong>Xếp loại:</strong> {safe_rank}</p>

        <h3>Bảng điểm học phần</h3>
        <table>
            <tr>
                <th>Học phần</th>
                <th>Điểm</th>
            </tr>
    """

    for course, score in student["scores"].items():
        body += f"""
            <tr>
                <td>{escape(course)}</td>
                <td>{escape(str(score))}</td>
            </tr>
        """

    body += f"""
        </table>

        <p>
            <a href="{export_url}">Tải bảng điểm (CSV)</a>
        </p>
        <p>
            Link rút gọn:
            <a href="{short_url}">{escape(short_url)}</a>
        </p>
        <p>
            <a href="{url_for('student_list')}">Quay lại danh sách</a>
        </p>
    """

    return layout("Chi tiết sinh viên", body)


# =========================================================
# CÂU 4: LINK RÚT GỌN - REDIRECT 301
# =========================================================

@app.route("/sv/<mssv>")
def short_student(mssv):
    if mssv not in STUDENTS:
        abort(
            404,
            description=f"Không có sinh viên với MSSV = {mssv}."
        )

    return redirect(
        url_for("student_detail", mssv=mssv),
        code=301
    )


# =========================================================
# CÂU 5: XUẤT BẢNG ĐIỂM CSV
# =========================================================

@app.route("/students/<mssv>/export")
def export_scores(mssv):
    if mssv not in STUDENTS:
        abort(
            404,
            description=f"Không có sinh viên với MSSV = {mssv}."
        )

    student = STUDENTS[mssv]

    csv_content = "hoc_phan,diem\n"

    for course, score in student["scores"].items():
        csv_content += f"{escape(course)},{score}\n"

    response = make_response(
        "\ufeff" + csv_content
    )

    response.headers["Content-Type"] = (
        "text/csv; charset=utf-8"
    )

    response.headers["Content-Disposition"] = (
        f"attachment; filename=diem_{mssv}.csv"
    )

    return response


# =========================================================
# CÂU 6: TÌM KIẾM AN TOÀN - CHỐNG XSS
# =========================================================

@app.route("/search")
def search():
    keyword = request.args.get("q", "").strip()
    safe_keyword = escape(keyword)

    results = []

    if keyword:
        keyword_lower = keyword.casefold()

        for mssv, student in STUDENTS.items():
            if (
                keyword_lower in student["name"].casefold()
                or keyword_lower in mssv.casefold()
            ):
                results.append(student_summary(mssv))

    body = f"""
        <h2>Tìm kiếm sinh viên</h2>

        <form action="{url_for('search')}" method="GET">
            <input
                type="text"
                name="q"
                placeholder="Nhập họ tên hoặc MSSV"
                value="{safe_keyword}"
            >
            <button type="submit">Tìm kiếm</button>
        </form>
    """

    if keyword:
        body += (
            f"<h3>Tìm thấy {len(results)} kết quả "
            f"cho &quot;{safe_keyword}&quot;</h3>"
        )

        if results:
            body += "<ul>"

            for student in results:
                detail_url = url_for(
                    "student_detail",
                    mssv=student["mssv"]
                )

                body += (
                    f'<li><a href="{detail_url}">'
                    f'{escape(student["name"])}'
                    f' - {escape(student["mssv"])}'
                    f'</a></li>'
                )

            body += "</ul>"
        else:
            body += "<p>Không tìm thấy sinh viên phù hợp.</p>"

    return layout("Tìm kiếm sinh viên", body)

# =========================================================
# PART 2 - JSON API
# Q7: API đọc dữ liệu
# =========================================================

@app.route("/api/students", methods=["GET"])
def api_students():
    students = list(STUDENTS.keys())

    # Lọc theo lớp
    lop = request.args.get("lop", "").strip()

    if lop:
        students = [
            mssv for mssv in students
            if STUDENTS[mssv]["lop"].casefold() == lop.casefold()
        ]

    # Lọc theo điểm trung bình
    min_avg = None

    if "min_avg" in request.args:
        raw_min_avg = request.args.get("min_avg", "").strip()

        try:
            min_avg = float(raw_min_avg)

            if not math.isfinite(min_avg):
                raise ValueError

        except ValueError:
            abort(400, description="Tham số min_avg phải là số hợp lệ.")

    result = []

    for mssv in students:
        summary = student_summary(mssv)

        if min_avg is not None:
            # Bỏ qua sinh viên chưa có điểm
            if summary["average"] is None:
                continue

            if summary["average"] < min_avg:
                continue

        result.append(summary)

    return jsonify(result)


@app.route("/api/students/<mssv>", methods=["GET"])
def api_student_detail(mssv):
    if mssv not in STUDENTS:
        abort(404, description="Không tìm thấy sinh viên.")

    return jsonify(student_summary(mssv))


# =========================================================
# Q8: API quản lý điểm một học phần
# GET, PUT, DELETE
# =========================================================

@app.route(
    "/api/students/<mssv>/scores/<course>",
    methods=["GET", "PUT", "DELETE"]
)
def api_student_score(mssv, course):

    # Kiểm tra sinh viên
    if mssv not in STUDENTS:
        abort(404, description="Không tìm thấy sinh viên.")

    scores = STUDENTS[mssv]["scores"]

    # Chuẩn hóa mã học phần thành chữ hoa
    course = course.upper()

    # -----------------------------------------------------
    # GET: Xem điểm học phần
    # -----------------------------------------------------
    if request.method == "GET":

        if course not in scores:
            abort(404, description="Sinh viên chưa có điểm học phần này.")

        return jsonify({
            "mssv": mssv,
            "course": course,
            "score": scores[course]
        })

    # -----------------------------------------------------
    # PUT: Thêm hoặc cập nhật điểm
    # -----------------------------------------------------
    if request.method == "PUT":

        if "score" not in request.args:
            abort(400, description="Thiếu tham số score.")

        raw_score = request.args.get("score", "").strip()

        try:
            score = float(raw_score)

            if not math.isfinite(score):
                raise ValueError

        except ValueError:
            abort(400, description="Điểm phải là một số hợp lệ.")

        if score < 0 or score > 10:
            abort(400, description="Điểm phải nằm trong khoảng từ 0 đến 10.")

        # Xác định thêm mới hay cập nhật
        is_new = course not in scores

        # Lưu điểm
        scores[course] = score

        response = jsonify({
            "mssv": mssv,
            "course": course,
            "score": scores[course],
            "average": average(scores)
        })

        if is_new:
            response.status_code = 201

            response.headers["Location"] = url_for(
                "api_student_score",
                mssv=mssv,
                course=course
            )
        else:
            response.status_code = 200

        return response

    # -----------------------------------------------------
    # DELETE: Xóa điểm học phần
    # -----------------------------------------------------
    if request.method == "DELETE":

        if course not in scores:
            abort(404, description="Sinh viên chưa có điểm học phần này.")

        del scores[course]

        return "", 204

# =========================================================
# PART 3 - Q9: TRANG LỖI THỐNG NHẤT
# =========================================================

@app.errorhandler(400)
@app.errorhandler(404)
@app.errorhandler(405)
def handle_error(error):

    status_code = error.code

    error_titles = {
        400: "Dữ liệu không hợp lệ",
        404: "Không tìm thấy",
        405: "Phương thức không được hỗ trợ"
    }

    title = error_titles.get(status_code, "Đã xảy ra lỗi")
    detail = error.description

    # API: trả về JSON
    if request.path.startswith("/api/"):
        response = jsonify({
            "error": title,
            "detail": detail
        })
        response.status_code = status_code
        return response

    # Web thông thường: trả về HTML
    body = f"""
        <h2>{escape(title)}</h2>
        <p>Mã lỗi: {status_code}</p>
        <p>{escape(detail)}</p>
        <p><a href="{url_for('home')}">Quay về trang chủ</a></p>
    """

    return layout("Lỗi", body), status_code


if __name__ == "__main__":
    app.run(debug=True, port=8000)
