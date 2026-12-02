
from flask import Flask, url_for, jsonify

app = Flask(__name__)


# Trang chủ
@app.route("/")
def index():
    return """
    <h1>Bài 6 - Dự đoán kết quả url_for</h1>
    <ul>
        <li><a href="/about">About</a></li>
        <li><a href="/post/7">Post 7</a></li>
        <li><a href="/user/Nguyen%20An">User Profile</a></li>
        <li><a href="/search?q=flask">Search</a></li>
        <li><a href="/menu">Menu</a></li>
    </ul>
    """


# Route giới thiệu
@app.route("/about")
def about():
    return "<h1>About - Giới thiệu ứng dụng Flask</h1>"


# Route chi tiết bài viết
@app.route("/post/<int:post_id>")
def post_detail(post_id):
    return jsonify({
        "post_id": post_id,
        "message": f"Đây là bài viết số {post_id}"
    })


# Route thông tin người dùng
@app.route("/user/<username>")
def user_profile(username):
    return jsonify({
        "username": username,
        "message": f"Xin chào {username}"
    })


# Route tìm kiếm
@app.route("/search")
def search():
    from flask import request

    keyword = request.args.get("q", "")

    return jsonify({
        "keyword": keyword,
        "message": f"Kết quả tìm kiếm cho: {keyword}"
    })


# Route menu: liệt kê 5 liên kết bằng url_for
@app.route("/menu")
def menu():
    links = [
        {
            "name": "Trang giới thiệu",
            "url": url_for("about")
        },
        {
            "name": "Bài viết số 7",
            "url": url_for("post_detail", post_id=7)
        },
        {
            "name": "Hồ sơ Nguyễn An",
            "url": url_for("user_profile", username="Nguyễn An")
        },
        {
            "name": "Tìm kiếm Flask",
            "url": url_for("search", q="flask & python")
        },
        {
            "name": "Trang chủ",
            "url": url_for("index")
        }
    ]

    html = "<h1>Bài 6 - Menu liên kết</h1><ul>"

    for link in links:
        html += (
            f'<li><a href="{link["url"]}">'
            f'{link["name"]}</a></li>'
        )

    html += "</ul>"

    return html


if __name__ == "__main__":
    app.run(debug=True, port=8006)
