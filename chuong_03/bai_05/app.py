
from flask import Flask, jsonify, url_for
from werkzeug.routing import BaseConverter


app = Flask(__name__)


# Custom converter nhận danh sách số nguyên phân cách bằng dấu phẩy
class ListConverter(BaseConverter):

    # Chỉ chấp nhận các số nguyên, có thể âm
    regex = r"-?\d+(,-?\d+)*"

    # Chuyển chuỗi URL thành danh sách số nguyên
    def to_python(self, value):
        return [int(number) for number in value.split(",")]

    # Chuyển danh sách số nguyên thành chuỗi URL
    def to_url(self, value):
        return ",".join(str(number) for number in value)


# Đăng ký converter với Flask
app.url_map.converters["list"] = ListConverter


@app.route("/")
def index():
    return """
    <h1>Bài 5 - Custom Converter</h1>
    <p>Thử các đường dẫn sau:</p>
    <ul>
        <li><a href="/sum/1,2,3">/sum/1,2,3</a></li>
        <li><a href="/sum/5">/sum/5</a></li>
        <li><a href="/sum/-1,4,10">/sum/-1,4,10</a></li>
    </ul>
    """


# Route sử dụng converter list
@app.route("/sum/<list:numbers>")
def sum_numbers(numbers):
    return jsonify({
        "numbers": numbers,
        "sum": sum(numbers)
    })


@app.route("/generate-url")
def generate_url():
    generated_url = url_for(
        "sum_numbers",
        numbers=[4, 5, 6]
    )

    return jsonify({
        "generated_url": generated_url
    })


if __name__ == "__main__":
    app.run(debug=True, port=8005)
