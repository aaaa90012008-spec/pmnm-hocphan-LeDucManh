from flask import Flask, render_template, request

app = Flask(__name__)

OPERATORS = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": lambda a, b: a / b,
}


def parse_number(value):
    """Đọc số nguyên/thập phân, chấp nhận dấu phẩy hoặc dấu chấm."""
    normalized = value.strip().replace(",", ".")
    if not normalized:
        raise ValueError("Vui lòng nhập một số.")
    return float(normalized)


@app.route("/", methods=["GET", "POST"])
def calculator():
    values = {"a": "", "op": "+", "b": ""}
    errors = {"a": "", "op": "", "b": ""}
    result = None
    expression = None

    if request.method == "POST":
        values = {
            "a": request.form.get("a", "").strip(),
            "op": request.form.get("op", "+").strip(),
            "b": request.form.get("b", "").strip(),
        }

        a = b = None
        try:
            a = parse_number(values["a"])
        except ValueError as exc:
            errors["a"] = str(exc)

        try:
            b = parse_number(values["b"])
        except ValueError as exc:
            errors["b"] = str(exc)

        if values["op"] not in OPERATORS:
            errors["op"] = "Phép toán không hợp lệ."

        if not errors["a"] and not errors["b"] and not errors["op"]:
            if values["op"] == "/" and b == 0:
                errors["b"] = "Không thể chia cho 0."
            else:
                result = OPERATORS[values["op"]](a, b)
                # Hiển thị số gọn, không thêm .0 khi là số nguyên.
                result_text = f"{result:.10g}"
                expression = (
                    f"{values['a'].replace(',', '.')} "
                    f"{values['op']} "
                    f"{values['b'].replace(',', '.')} = {result_text}"
                )

    return render_template(
        "index.html",
        values=values,
        errors=errors,
        result=result,
        expression=expression,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5011)
