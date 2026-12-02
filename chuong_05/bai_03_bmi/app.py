from flask import Flask, render_template, request

app = Flask(__name__)


def parse_measurement(value, label, minimum, maximum):
    """Đọc số thập phân có dấu phẩy/chấm và kiểm tra giới hạn."""
    normalized = value.strip().replace(",", ".")
    if not normalized:
        raise ValueError("Vui lòng nhập một số.")
    try:
        number = float(normalized)
    except ValueError:
        raise ValueError("Vui lòng nhập một số.")
    if not minimum <= number <= maximum:
        raise ValueError(f"Giá trị phải từ {minimum:g} đến {maximum:g}.")
    return number


@app.route("/", methods=["GET", "POST"])
def bmi_calculator():
    values = {"height": "", "weight": ""}
    errors = {"height": "", "weight": ""}
    bmi = None
    category = None
    css_class = None
    lower_weight = None
    upper_weight = None

    if request.method == "POST":
        values = {
            "height": request.form.get("height", "").strip(),
            "weight": request.form.get("weight", "").strip(),
        }

        height = weight = None
        try:
            height = parse_measurement(values["height"], "Chiều cao", 50, 250)
        except ValueError as exc:
            errors["height"] = f"Lỗi ô chiều cao: {exc}"

        try:
            weight = parse_measurement(values["weight"], "Cân nặng", 10, 300)
        except ValueError as exc:
            errors["weight"] = f"Lỗi ô cân nặng: {exc}"

        if not any(errors.values()):
            height_m = height / 100
            bmi_value = weight / (height_m ** 2)
            bmi = round(bmi_value, 1)

            # Phân loại theo ngưỡng BMI châu Á trong slide.
            if bmi_value < 18.5:
                category, css_class = "Thiếu cân", "yellow"
            elif bmi_value < 23:
                category, css_class = "Bình thường", "green"
            elif bmi_value < 25:
                category, css_class = "Thừa cân", "yellow"
            else:
                category, css_class = "Béo phì", "red"

            # Khoảng cân nặng ứng với BMI 18,5 đến 22,9.
            lower_weight = round(18.5 * height_m ** 2, 1)
            upper_weight = round(22.9 * height_m ** 2, 1)

    return render_template(
        "index.html",
        values=values,
        errors=errors,
        bmi=bmi,
        category=category,
        css_class=css_class,
        lower_weight=lower_weight,
        upper_weight=upper_weight,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5003)
