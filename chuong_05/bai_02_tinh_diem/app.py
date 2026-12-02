from flask import Flask, render_template, request

app = Flask(__name__)


def parse_score(value):
    """Hàm kiểm tra dùng chung cho cả ba ô điểm."""
    normalized = value.strip().replace(",", ".")
    if not normalized:
        raise ValueError("Vui lòng nhập điểm.")
    try:
        score = float(normalized)
    except ValueError:
        raise ValueError("Vui lòng nhập một số.")
    if not 0 <= score <= 10:
        raise ValueError("Điểm phải từ 0 đến 10.")
    return score


@app.route("/", methods=["GET", "POST"])
def grade_calculator():
    values = {"cc": "", "gk": "", "ck": ""}
    errors = {"cc": "", "gk": "", "ck": ""}
    total = None
    letter = None
    note = None

    if request.method == "POST":
        values = {
            "cc": request.form.get("cc", "").strip(),
            "gk": request.form.get("gk", "").strip(),
            "ck": request.form.get("ck", "").strip(),
        }

        scores = {}
        for field in ("cc", "gk", "ck"):
            try:
                scores[field] = parse_score(values[field])
            except ValueError as exc:
                errors[field] = str(exc)

        if not any(errors.values()):
            # Trọng số: chuyên cần 10%, giữa kỳ 30%, cuối kỳ 60%.
            total = round(
                scores["cc"] * 0.10
                + scores["gk"] * 0.30
                + scores["ck"] * 0.60,
                1,
            )

            # Điểm liệt cuối kỳ được xét trước xếp loại tổng.
            if scores["ck"] < 1:
                letter = "F"
                note = "Điểm cuối kỳ dưới 1 – điểm liệt."
            elif total >= 8.5:
                letter = "A"
            elif total >= 7.0:
                letter = "B"
            elif total >= 5.5:
                letter = "C"
            elif total >= 4.0:
                letter = "D"
            else:
                letter = "F"

    return render_template(
        "index.html",
        values=values,
        errors=errors,
        total=total,
        letter=letter,
        note=note,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5002)
