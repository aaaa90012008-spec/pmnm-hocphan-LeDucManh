from flask import Flask, render_template
from data import MENU

app = Flask(__name__)

@app.template_filter("vnd")
def vnd(value):
    return f"{int(round(value)):,}".replace(",", ".") + " đ"

@app.route("/")
@app.route("/menu")
def menu():
    return render_template("menu.html", menu=MENU)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
