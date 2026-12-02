from math import ceil
from flask import Flask, abort, render_template, request
from data import MENU, SHOP

app = Flask(__name__)

@app.template_filter("vnd")
def vnd(value):
    return f"{int(round(value)):,}".replace(",", ".") + " đ"

@app.context_processor
def inject_shop():
    return {"shop": SHOP}

@app.route("/")
def index():
    return render_template("index.html", page_title="Trang chủ")

@app.route("/menu")
def menu():
    raw_page = request.args.get("page", "1")
    try:
        page = int(raw_page)
    except (TypeError, ValueError):
        page = 1

    per_page = 3
    total_items = len(MENU)
    pages = ceil(total_items / per_page) if total_items else 1

    if page < 1 or page > pages:
        abort(404, description="Trang thực đơn không tồn tại.")

    start = (page - 1) * per_page
    items = MENU[start:start + per_page]
    return render_template("menu.html", page_title="Thực đơn",
                           items=items, page=page, pages=pages,
                           total_items=total_items)

@app.route("/contact")
def contact():
    return render_template("contact.html", page_title="Liên hệ")

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html", page_title="Không tìm thấy",
                           error_detail=error.description or
                           "Trang bạn yêu cầu không tồn tại."), 404

if __name__ == "__main__":
    app.run(debug=True, port=5001)
