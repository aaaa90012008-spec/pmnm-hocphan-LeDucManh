from flask import Flask, request, jsonify, abort, redirect
from flask import url_for, make_response
from markupsafe import escape

app = Flask(__name__)

# Cấu hình JSON hiển thị tiếng Việt có dấu
app.json.ensure_ascii = False


# =========================================================
# PHẦN 0.2 - DỮ LIỆU MẪU
# =========================================================

STUDENTS = {
    "23T1020001": {
        "name": "Nguyễn Văn An",
        "lop": "K47A",
        "scores": {
            "PMMNM": 8.5,
            "CSDL": 7.0,
            "MMT": 9.0
        }
    },
    "23T1020002": {
        "name": "Trần Thị Bình",
        "lop": "K47A",
        "scores": {
            "PMMNM": 6.0,
            "CSDL": 5.5,
            "MMT": 7.0
        }
    },
    "23T1020003": {
        "name": "Lê Hoàng Cường",
        "lop": "K47B",
        "scores": {
            "PMMNM": 9.5,
            "CSDL": 9.0
        }
    },
    "23T1020004": {
        "name": "Phạm Minh Dũng",
        "lop": "K47B",
        "scores": {
            "PMMNM": 4.0,
            "CSDL": 3.5,
            "MMT": 5.0
        }
    },
    "23T1020005": {
        "name": "Hoàng Thu Hà",
        "lop": "K47A",
        "scores": {}
    },
    "23T1020006": {
        "name": "Võ Quốc Khánh",
        "lop": "K47C",
        "scores": {
            "PMMNM": 7.5,
            "MMT": 8.0
        }
    }
}


# =========================================================
# PHẦN 0.3 - CÁC HÀM PHỤ
# =========================================================

def average(scores):
    """
    Tính điểm trung bình cộng, làm tròn 2 chữ số.
    Nếu danh sách điểm rỗng, trả về None.
    """
    if not scores:
        return None

    return round(sum(scores.values()) / len(scores), 2)


def rank(avg):
    """
    Xếp loại sinh viên theo điểm trung bình.
    """
    if avg is None:
        return "Chưa có điểm"
    elif avg >= 8.5:
        return "Giỏi"
    elif avg >= 7.0:
        return "Khá"
    elif avg >= 5.0:
        return "Trung bình"
    else:
        return "Yếu"


def student_summary(mssv):
    """
    Tổng hợp thông tin một sinh viên.
    """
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
# PHẦN 0.4 - HÀM TẠO KHUNG TRANG HTML
# =========================================================

def layout(title, body):
    """
    Tạo khung HTML dùng chung cho toàn bộ ứng dụng.

    title: tiêu đề trang, phải được escape.
    body: nội dung HTML đã được xử lý an toàn tại nơi tạo.
    """
    safe_title = escape(title)

    return f"""
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{safe_title} - Sổ điểm</title>

        <style>
            * {{
                box-sizing: border-box;
            }}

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

            header h1 {{
                margin-top: 0;
            }}

            nav {{
                margin-top: 18px;
            }}

            nav a {{
                color: white;
                margin-right: 20px;
                text-decoration: none;
                font-weight: bold;
            }}

            nav a:hover {{
                text-decoration: underline;
            }}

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

            th {{
                background: #eaf1fb;
            }}

            a {{
                color: #2563eb;
            }}

            input, select, button {{
                padding: 9px;
                margin: 5px;
            }}

            footer {{
                text-align: center;
                color: #64748b;
                padding: 20px;
                font-size: 13px;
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

        <main>
            {body}
        </main>

        <footer>
            Học phần Phần mềm mã nguồn mở · Chương 3
        </footer>
    </body>
    </html>
    """


# =========================================================
# CÁC ROUTE TẠM THỜI - SẼ HOÀN THIỆN Ở PHẦN 1
# =========================================================

@app.route("/")
def home():
    body = """
        <h2>Chào mừng đến với Sổ điểm lớp học</h2>
        <p>Hệ thống quản lý thông tin và điểm học tập của sinh viên.</p>
        <p>Các chức năng sẽ được hoàn thiện trong Phần 1.</p>
    """
    return layout("Trang chủ", body)


@app.route("/students")
def student_list():
    body = """
        <h2>Danh sách sinh viên</h2>
        <p>Chức năng đang được xây dựng.</p>
    """
    return layout("Sinh viên", body)


@app.route("/search")
def search():
    body = """
        <h2>Tìm kiếm sinh viên</h2>
        <p>Chức năng đang được xây dựng.</p>
    """
    return layout("Tìm kiếm", body)


if __name__ == "__main__":
    app.run(debug=True, port=8000)