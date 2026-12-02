import os, uuid
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, render_template, redirect, url_for, request, session, flash, abort, current_app
from werkzeug.utils import secure_filename
from sqlalchemy import func, or_
from config import Config
from extensions import db, csrf, migrate
from models import Category, Book, Order, OrderItem, OrderHistory
from forms import CheckoutForm, BookForm, CategoryForm, StatusForm
from seed import seed_data

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
FREE_SHIPPING_LIMIT = 200000
SHIPPING_FEE = 20000
VALID_STATUSES = ["Chờ xác nhận", "Đang giao", "Hoàn tất", "Đã huỷ"]

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app); csrf.init_app(app); migrate.init_app(app, db)
    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    @app.template_filter("money")
    def money(value):
        return f"{int(value or 0):,}".replace(",", ".") + " đ"

    @app.context_processor
    def inject_cart_count():
        cart = session.get("cart", {})
        return {"cart_count": sum(int(v) for v in cart.values())}

    def cart_details():
        cart = session.get("cart", {})
        rows, subtotal = [], 0
        for book_id, quantity in cart.items():
            book = db.session.get(Book, int(book_id))
            if book and quantity > 0:
                line = book.price * quantity
                rows.append({"book": book, "quantity": quantity, "line_total": line})
                subtotal += line
        return rows, subtotal

    def allowed_file(filename):
        return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

    @app.route("/")
    def index():
        return redirect(url_for("book_list"))

    @app.route("/books")
    def book_list():
        query = Book.query
        keyword = request.args.get("q", "").strip()
        category_id = request.args.get("category", type=int)
        if keyword:
            query = query.filter(or_(Book.title.ilike(f"%{keyword}%"), Book.author.ilike(f"%{keyword}%")))
        if category_id:
            query = query.filter(Book.category_id == category_id)
        books = query.order_by(Book.created_at.desc(), Book.id.desc()).all()
        return render_template("store/books.html", books=books, categories=Category.query.order_by(Category.name).all(),
                               keyword=keyword, selected_category=category_id)

    @app.route("/books/<int:book_id>")
    def book_detail(book_id):
        book = db.session.get(Book, book_id)
        if not book: abort(404)
        return render_template("store/book_detail.html", book=book,
                               in_cart=session.get("cart", {}).get(str(book_id), 0))

    @app.post("/cart/add/<int:book_id>")
    def cart_add(book_id):
        book = db.session.get(Book, book_id)
        if not book: abort(404)
        quantity = request.form.get("quantity", 1, type=int)
        if quantity < 1 or quantity > book.stock - session.get("cart", {}).get(str(book_id), 0):
            flash("Số lượng không hợp lệ hoặc vượt quá tồn kho.", "danger")
        else:
            cart = session.get("cart", {})
            cart[str(book_id)] = cart.get(str(book_id), 0) + quantity
            session["cart"] = cart
            flash(f"Đã thêm {quantity} × {book.title} vào giỏ hàng.", "success")
        return redirect(request.form.get("next") or url_for("book_detail", book_id=book_id))

    @app.route("/cart")
    def cart():
        rows, subtotal = cart_details()
        return render_template("store/cart.html", rows=rows, subtotal=subtotal)

    @app.post("/cart/update/<int:book_id>")
    def cart_update(book_id):
        book = db.session.get(Book, book_id)
        if not book: abort(404)
        quantity = request.form.get("quantity", type=int)
        cart_data = session.get("cart", {})
        if quantity is None or quantity < 0 or quantity > book.stock:
            flash("Số lượng không hợp lệ.", "danger")
        elif quantity == 0:
            cart_data.pop(str(book_id), None)
        else:
            cart_data[str(book_id)] = quantity
        session["cart"] = cart_data
        return redirect(url_for("cart"))

    @app.post("/cart/remove/<int:book_id>")
    def cart_remove(book_id):
        cart_data = session.get("cart", {})
        cart_data.pop(str(book_id), None); session["cart"] = cart_data
        flash("Đã xoá sách khỏi giỏ hàng.", "info")
        return redirect(url_for("cart"))

    @app.post("/cart/clear")
    def cart_clear():
        session["cart"] = {}
        flash("Đã xoá toàn bộ giỏ hàng.", "info")
        return redirect(url_for("cart"))

    @app.route("/checkout", methods=["GET", "POST"])
    def checkout():
        rows, subtotal = cart_details()
        if not rows:
            flash("Giỏ hàng đang trống.", "warning")
            return redirect(url_for("cart"))
        form = CheckoutForm()
        shipping = 0 if subtotal >= FREE_SHIPPING_LIMIT else SHIPPING_FEE
        if form.validate_on_submit():
            # Recheck inventory immediately before creating the order.
            for row in rows:
                book = db.session.get(Book, row["book"].id)
                if not book or book.stock < row["quantity"]:
                    flash(f"Sách {row['book'].title} không đủ tồn kho. Vui lòng cập nhật giỏ hàng.", "danger")
                    return redirect(url_for("cart"))
            order = Order(customer_name=form.customer_name.data.strip(), phone=form.phone.data,
                          email=form.email.data or "", address=form.address.data.strip(),
                          note=form.note.data or "", payment_method=form.payment_method.data,
                          subtotal=subtotal, shipping_fee=shipping, total=subtotal+shipping,
                          status="Chờ xác nhận")
            db.session.add(order); db.session.flush()
            for row in rows:
                book = db.session.get(Book, row["book"].id)
                db.session.add(OrderItem(order=order, book=book, book_title=book.title,
                                         unit_price=book.price, quantity=row["quantity"]))
                book.stock -= row["quantity"]
            db.session.add(OrderHistory(order=order, status="Chờ xác nhận"))
            db.session.commit()
            session["cart"] = {}
            flash("Đặt hàng thành công!", "success")
            return redirect(url_for("order_success", order_id=order.id))
        return render_template("store/checkout.html", form=form, rows=rows, subtotal=subtotal,
                               shipping=shipping, total=subtotal+shipping)

    @app.route("/orders/<int:order_id>")
    def order_success(order_id):
        order = db.session.get(Order, order_id)
        if not order: abort(404)
        return render_template("store/order_success.html", order=order)

    # ---------------- ADMIN ----------------
    @app.route("/admin")
    def admin_dashboard():
        month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        book_count = Book.query.count()
        pending_count = Order.query.filter_by(status="Chờ xác nhận").count()
        revenue = db.session.query(func.coalesce(func.sum(Order.total), 0)).filter(
            Order.status == "Hoàn tất", Order.created_at >= month_start).scalar()
        low_stock = Book.query.filter(Book.stock <= 5).order_by(Book.stock).all()
        latest_orders = Order.query.order_by(Order.created_at.desc()).limit(5).all()
        return render_template("admin/dashboard.html", book_count=book_count, pending_count=pending_count,
                               revenue=revenue, low_stock=low_stock, latest_orders=latest_orders)

    @app.route("/admin/books")
    def admin_books():
        query = Book.query
        keyword = request.args.get("q", "").strip()
        category_id = request.args.get("category", type=int)
        stock_filter = request.args.get("stock", "")
        if keyword: query = query.filter(or_(Book.title.ilike(f"%{keyword}%"), Book.author.ilike(f"%{keyword}%")))
        if category_id: query = query.filter(Book.category_id == category_id)
        if stock_filter == "available": query = query.filter(Book.stock > 5)
        elif stock_filter == "low": query = query.filter(Book.stock.between(1, 5))
        elif stock_filter == "out": query = query.filter(Book.stock == 0)
        page = request.args.get("page", 1, type=int)
        pagination = query.order_by(Book.created_at.desc(), Book.id.desc()).paginate(page=page, per_page=5, error_out=False)
        return render_template("admin/books.html", pagination=pagination, categories=Category.query.all(),
                               keyword=keyword, category_id=category_id, stock_filter=stock_filter)

    def fill_category_choices(form):
        form.category_id.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]

    def save_cover(file, old_name=""):
        if not file or not file.filename: return old_name
        if not allowed_file(file.filename):
            raise ValueError("Ảnh bìa chỉ nhận JPG, PNG hoặc WEBP.")
        ext = file.filename.rsplit(".", 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{ext}"
        file.save(Path(current_app.config["UPLOAD_FOLDER"]) / filename)
        if old_name:
            old_path = Path(current_app.config["UPLOAD_FOLDER"]) / old_name
            if old_path.exists(): old_path.unlink()
        return filename

    @app.route("/admin/books/new", methods=["GET", "POST"])
    @app.route("/admin/books/<int:book_id>/edit", methods=["GET", "POST"])
    def admin_book_form(book_id=None):
        book = db.session.get(Book, book_id) if book_id else None
        if book_id and not book: abort(404)
        form = BookForm(obj=book); fill_category_choices(form)
        if form.validate_on_submit():
            duplicate = Book.query.filter(func.lower(Book.title) == form.title.data.strip().lower())
            if book: duplicate = duplicate.filter(Book.id != book.id)
            if duplicate.first():
                flash("Tên sách đã tồn tại.", "danger")
            else:
                try:
                    image_name = save_cover(form.cover.data, book.cover_image if book else "")
                    if not book: book = Book()
                    form.populate_obj(book)
                    book.title = form.title.data.strip()
                    book.cover_image = image_name
                    if not book.created_at: book.created_at = datetime.utcnow()
                    db.session.add(book); db.session.commit()
                    flash("Đã lưu thông tin sách.", "success")
                    return redirect(url_for("admin_books"))
                except ValueError as exc:
                    flash(str(exc), "danger")
        return render_template("admin/book_form.html", form=form, book=book)

    @app.post("/admin/books/<int:book_id>/delete")
    def admin_book_delete(book_id):
        book = db.session.get(Book, book_id)
        if not book: abort(404)
        if OrderItem.query.filter_by(book_id=book.id).first():
            flash("Không thể xoá sách đã xuất hiện trong đơn hàng.", "danger")
        else:
            if book.cover_image:
                p = Path(current_app.config["UPLOAD_FOLDER"]) / book.cover_image
                if p.exists(): p.unlink()
            db.session.delete(book); db.session.commit()
            flash("Đã xoá sách.", "success")
        return redirect(url_for("admin_books"))

    @app.route("/admin/categories", methods=["GET", "POST"])
    def admin_categories():
        form = CategoryForm()
        edit_id = request.args.get("edit", type=int)
        editing = db.session.get(Category, edit_id) if edit_id else None
        if edit_id and not editing: abort(404)
        if editing and request.method == "GET":
            form.name.data = editing.name; form.description.data = editing.description
        if form.validate_on_submit():
            duplicate = Category.query.filter(func.lower(Category.name) == form.name.data.strip().lower())
            if editing: duplicate = duplicate.filter(Category.id != editing.id)
            if duplicate.first():
                flash("Danh mục đã tồn tại.", "danger")
            elif editing:
                editing.name = form.name.data.strip(); editing.description = form.description.data or ""
                db.session.commit(); flash("Đã cập nhật danh mục.", "success")
                return redirect(url_for("admin_categories"))
            else:
                db.session.add(Category(name=form.name.data.strip(), description=form.description.data or ""))
                db.session.commit(); flash("Đã thêm danh mục.", "success")
                return redirect(url_for("admin_categories"))
        rows = db.session.query(Category, func.count(Book.id)).outerjoin(Book).group_by(Category.id).order_by(Category.name).all()
        return render_template("admin/categories.html", rows=rows, form=form, editing=editing)

    @app.post("/admin/categories/<int:category_id>/delete")
    def admin_category_delete(category_id):
        category = db.session.get(Category, category_id)
        if not category: abort(404)
        count = Book.query.filter_by(category_id=category.id).count()
        if count:
            flash(f'Không thể xoá "{category.name}": còn {count} sách.', "danger")
        else:
            db.session.delete(category); db.session.commit(); flash("Đã xoá danh mục.", "success")
        return redirect(url_for("admin_categories"))

    @app.route("/admin/orders")
    def admin_orders():
        status = request.args.get("status", "")
        keyword = request.args.get("q", "").strip()
        query = Order.query
        if status in VALID_STATUSES: query = query.filter_by(status=status)
        if keyword:
            if keyword.isdigit(): query = query.filter(Order.id == int(keyword))
            else: query = query.filter(or_(Order.customer_name.ilike(f"%{keyword}%"), Order.phone.ilike(f"%{keyword}%")))
        counts = {s: Order.query.filter_by(status=s).count() for s in VALID_STATUSES}
        page = request.args.get("page", 1, type=int)
        pagination = query.order_by(Order.created_at.desc()).paginate(page=page, per_page=10, error_out=False)
        total_value = db.session.query(func.coalesce(func.sum(Order.total), 0)).select_from(query.subquery()).scalar()
        return render_template("admin/orders.html", pagination=pagination, status=status, keyword=keyword,
                               counts=counts, total_value=total_value)

    @app.route("/admin/orders/<int:order_id>", methods=["GET", "POST"])
    def admin_order_detail(order_id):
        order = db.session.get(Order, order_id)
        if not order: abort(404)
        form = StatusForm()
        if order.status in ("Hoàn tất", "Đã huỷ"):
            form = None
        elif form and form.validate_on_submit():
            new_status = form.status.data
            allowed = {"Chờ xác nhận": ["Đang giao", "Đã huỷ"], "Đang giao": ["Hoàn tất", "Đã huỷ"]}
            if new_status not in allowed.get(order.status, []):
                flash("Chuyển trạng thái không hợp lệ.", "danger")
            else:
                if new_status == "Đã huỷ":
                    for item in order.items:
                        if item.book: item.book.stock += item.quantity
                order.status = new_status
                db.session.add(OrderHistory(order=order, status=new_status))
                db.session.commit(); flash("Đã cập nhật trạng thái đơn hàng.", "success")
                return redirect(url_for("admin_order_detail", order_id=order.id))
        if form:
            form.status.choices = [(s, s) for s in (["Đang giao", "Đã huỷ"] if order.status == "Chờ xác nhận" else ["Hoàn tất", "Đã huỷ"])]
        return render_template("admin/order_detail.html", order=order, form=form)

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def too_large(error):
        flash("Tệp tải lên vượt quá 2 MB.", "danger")
        return redirect(request.referrer or url_for("admin_books"))

    with app.app_context():
        db.create_all()
        seed_data()
    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
