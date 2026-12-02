
import sqlite3
from pathlib import Path
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, abort
)

# ==========================================
# 1. FLASK CONFIGURATION
# ==========================================

app = Flask(__name__)
app.secret_key = "book-manager-pro-2026"

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "database.db"

BOOKS_PER_PAGE = 8


# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ==========================================
# 3. DATABASE INITIALIZATION & MIGRATION
# ==========================================

def init_db():
    conn = get_db_connection()

    # Create categories table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT DEFAULT ''
        )
    """)

    # Create books table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            price REAL NOT NULL DEFAULT 0,
            quantity INTEGER NOT NULL DEFAULT 0,
            category_id INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (category_id)
                REFERENCES categories(id)
                ON DELETE RESTRICT
                ON UPDATE CASCADE
        )
    """)

    # Migration: add created_at if old database does not have it
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(books)").fetchall()
    ]

    if "created_at" not in columns:
        conn.execute("""
            ALTER TABLE books
            ADD COLUMN created_at TEXT
        """)

        conn.execute("""
            UPDATE books
            SET created_at = CURRENT_TIMESTAMP
            WHERE created_at IS NULL
        """)

    # Create useful indexes
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_books_category
        ON books(category_id)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_books_title
        ON books(title)
    """)

    # Insert sample categories only when the table is empty
    category_count = conn.execute(
        "SELECT COUNT(*) FROM categories"
    ).fetchone()[0]

    if category_count == 0:
        conn.executemany("""
            INSERT INTO categories(name, description)
            VALUES (?, ?)
        """, [
            ("Công nghệ thông tin", "Lập trình, phần mềm và công nghệ"),
            ("Văn học", "Văn học Việt Nam và thế giới"),
            ("Kinh tế", "Kinh doanh, tài chính và quản trị"),
            ("Khoa học", "Khoa học tự nhiên và nghiên cứu"),
            ("Kỹ năng sống", "Phát triển bản thân và kỹ năng")
        ])

    # Add demo books only when there are no books
    book_count = conn.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    if book_count == 0:
        samples = [
            ("Python Crash Course", "Eric Matthes", 350000, 25, "Công nghệ thông tin"),
            ("Clean Code", "Robert C. Martin", 420000, 18, "Công nghệ thông tin"),
            ("Lập trình Python cơ bản", "Nguyễn Văn A", 180000, 30, "Công nghệ thông tin"),
            ("Dế Mèn Phiêu Lưu Ký", "Tô Hoài", 85000, 40, "Văn học"),
            ("Nhà Giả Kim", "Paulo Coelho", 99000, 35, "Văn học"),
            ("Đắc Nhân Tâm", "Dale Carnegie", 110000, 20, "Kỹ năng sống"),
            ("Tư Duy Nhanh Và Chậm", "Daniel Kahneman", 210000, 12, "Kinh tế"),
            ("Lược Sử Thời Gian", "Stephen Hawking", 150000, 15, "Khoa học"),
            ("Kinh Tế Học Cơ Bản", "Thomas Sowell", 175000, 8, "Kinh tế"),
            ("Atomic Habits", "James Clear", 190000, 3, "Kỹ năng sống")
        ]

        for title, author, price, quantity, category_name in samples:
            category = conn.execute("""
                SELECT id FROM categories WHERE name = ?
            """, (category_name,)).fetchone()

            # Only insert if the category exists
            if category:
                conn.execute("""
                    INSERT INTO books(
                        title, author, price, quantity, category_id
                    )
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    title, author, price, quantity, category["id"]
                ))

    conn.commit()
    conn.close()


# ==========================================
# 4. DASHBOARD
# ==========================================

@app.route("/")
def dashboard():
    conn = get_db_connection()

    stats = conn.execute("""
        SELECT
            (SELECT COUNT(*) FROM categories) AS total_categories,
            (SELECT COUNT(*) FROM books) AS total_books,
            (SELECT COALESCE(SUM(quantity), 0) FROM books) AS total_quantity,
            (SELECT COALESCE(SUM(price * quantity), 0) FROM books) AS total_value
    """).fetchone()

    category_stats = conn.execute("""
        SELECT
            c.id,
            c.name,
            COUNT(b.id) AS total_books,
            COALESCE(SUM(b.quantity), 0) AS total_quantity
        FROM categories c
        LEFT JOIN books b ON c.id = b.category_id
        GROUP BY c.id, c.name
        ORDER BY total_books DESC, c.name
    """).fetchall()

    recent_books = conn.execute("""
        SELECT b.*, c.name AS category_name
        FROM books b
        JOIN categories c ON b.category_id = c.id
        ORDER BY b.id DESC
        LIMIT 5
    """).fetchall()

    low_stock = conn.execute("""
        SELECT b.*, c.name AS category_name
        FROM books b
        JOIN categories c ON b.category_id = c.id
        WHERE b.quantity <= 5
        ORDER BY b.quantity ASC
        LIMIT 5
    """).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        stats=stats,
        category_stats=category_stats,
        recent_books=recent_books,
        low_stock=low_stock
    )


# ==========================================
# 5. CATEGORY MANAGEMENT - CRUD
# ==========================================

@app.route("/categories")
def categories():
    keyword = request.args.get("keyword", "").strip()

    conn = get_db_connection()

    sql = """
        SELECT c.*,
               COUNT(b.id) AS total_books,
               COALESCE(SUM(b.quantity), 0) AS total_quantity
        FROM categories c
        LEFT JOIN books b ON c.id = b.category_id
        WHERE c.name LIKE ? OR c.description LIKE ?
        GROUP BY c.id
        ORDER BY c.id DESC
    """

    pattern = f"%{keyword}%"

    category_list = conn.execute(
        sql, (pattern, pattern)
    ).fetchall()

    conn.close()

    return render_template(
        "categories.html",
        categories=category_list,
        keyword=keyword
    )


@app.route("/categories/add", methods=["GET", "POST"])
def add_category():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()

        if not name:
            flash("Vui lòng nhập tên danh mục!", "error")
            return render_template(
                "category_form.html",
                category=None
            )

        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO categories(name, description)
                VALUES (?, ?)
            """, (name, description))

            conn.commit()
            flash("Thêm danh mục thành công!", "success")

        except sqlite3.IntegrityError:
            flash("Tên danh mục đã tồn tại!", "error")

        finally:
            conn.close()

        return redirect(url_for("categories"))

    return render_template(
        "category_form.html",
        category=None
    )


@app.route("/categories/edit/<int:id>", methods=["GET", "POST"])
def edit_category(id):
    conn = get_db_connection()

    category = conn.execute("""
        SELECT * FROM categories WHERE id = ?
    """, (id,)).fetchone()

    if category is None:
        conn.close()
        abort(404)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()

        if not name:
            conn.close()
            flash("Tên danh mục không được để trống!", "error")
            return redirect(url_for("edit_category", id=id))

        try:
            conn.execute("""
                UPDATE categories
                SET name = ?, description = ?
                WHERE id = ?
            """, (name, description, id))

            conn.commit()
            flash("Cập nhật danh mục thành công!", "success")

        except sqlite3.IntegrityError:
            flash("Tên danh mục đã tồn tại!", "error")

        finally:
            conn.close()

        return redirect(url_for("categories"))

    conn.close()

    return render_template(
        "category_form.html",
        category=category
    )


@app.route("/categories/delete/<int:id>", methods=["POST"])
def delete_category(id):
    conn = get_db_connection()

    try:
        conn.execute("""
            DELETE FROM categories WHERE id = ?
        """, (id,))

        conn.commit()
        flash("Xóa danh mục thành công!", "success")

    except sqlite3.IntegrityError:
        flash(
            "Không thể xóa danh mục đang có sách. "
            "Hãy chuyển hoặc xóa sách trước!",
            "error"
        )

    finally:
        conn.close()

    return redirect(url_for("categories"))


# ==========================================
# 6. BOOK MANAGEMENT - CRUD
# ==========================================

@app.route("/books")
def books():
    keyword = request.args.get("keyword", "").strip()
    category_id = request.args.get("category_id", type=int)

    page = request.args.get("page", 1, type=int)
    page = max(page or 1, 1)

    conn = get_db_connection()

    conditions = ["(b.title LIKE ? OR b.author LIKE ?)"]
    params = [f"%{keyword}%", f"%{keyword}%"]

    if category_id:
        conditions.append("b.category_id = ?")
        params.append(category_id)

    where_clause = " AND ".join(conditions)

    total = conn.execute(f"""
        SELECT COUNT(*)
        FROM books b
        WHERE {where_clause}
    """, params).fetchone()[0]

    total_pages = max(
        (total + BOOKS_PER_PAGE - 1) // BOOKS_PER_PAGE,
        1
    )

    page = min(page, total_pages)
    offset = (page - 1) * BOOKS_PER_PAGE

    book_list = conn.execute(f"""
        SELECT b.*, c.name AS category_name
        FROM books b
        JOIN categories c ON b.category_id = c.id
        WHERE {where_clause}
        ORDER BY b.id DESC
        LIMIT ? OFFSET ?
    """, params + [BOOKS_PER_PAGE, offset]).fetchall()

    category_list = conn.execute("""
        SELECT * FROM categories ORDER BY name
    """).fetchall()

    conn.close()

    return render_template(
        "books.html",
        books=book_list,
        categories=category_list,
        keyword=keyword,
        selected_category=category_id,
        page=page,
        total_pages=total_pages,
        total=total
    )


@app.route("/books/add", methods=["GET", "POST"])
def add_book():
    conn = get_db_connection()

    category_list = conn.execute("""
        SELECT * FROM categories ORDER BY name
    """).fetchall()

    if not category_list:
        conn.close()
        flash("Vui lòng tạo danh mục trước khi thêm sách!", "error")
        return redirect(url_for("categories"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category_id = request.form.get("category_id", type=int)

        try:
            price = float(request.form.get("price", 0))
            quantity = int(request.form.get("quantity", 0))
        except (ValueError, TypeError):
            conn.close()
            flash("Giá và số lượng không hợp lệ!", "error")
            return redirect(url_for("add_book"))

        if not title or not author or not category_id:
            conn.close()
            flash("Vui lòng nhập đầy đủ thông tin!", "error")
            return redirect(url_for("add_book"))

        if price < 0 or quantity < 0:
            conn.close()
            flash("Giá và số lượng không được âm!", "error")
            return redirect(url_for("add_book"))

        valid_category = conn.execute("""
            SELECT id FROM categories WHERE id = ?
        """, (category_id,)).fetchone()

        if valid_category is None:
            conn.close()
            flash("Danh mục được chọn không tồn tại!", "error")
            return redirect(url_for("add_book"))

        conn.execute("""
            INSERT INTO books(
                title, author, price, quantity, category_id
            )
            VALUES (?, ?, ?, ?, ?)
        """, (title, author, price, quantity, category_id))

        conn.commit()
        conn.close()

        flash("Thêm sách thành công!", "success")
        return redirect(url_for("books"))

    conn.close()

    return render_template(
        "book_form.html",
        book=None,
        categories=category_list
    )


@app.route("/books/edit/<int:id>", methods=["GET", "POST"])
def edit_book(id):
    conn = get_db_connection()

    book = conn.execute("""
        SELECT * FROM books WHERE id = ?
    """, (id,)).fetchone()

    if book is None:
        conn.close()
        abort(404)

    category_list = conn.execute("""
        SELECT * FROM categories ORDER BY name
    """).fetchall()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category_id = request.form.get("category_id", type=int)

        try:
            price = float(request.form.get("price", 0))
            quantity = int(request.form.get("quantity", 0))
        except (ValueError, TypeError):
            conn.close()
            flash("Giá và số lượng không hợp lệ!", "error")
            return redirect(url_for("edit_book", id=id))

        if not title or not author or not category_id:
            conn.close()
            flash("Vui lòng nhập đầy đủ thông tin!", "error")
            return redirect(url_for("edit_book", id=id))

        if price < 0 or quantity < 0:
            conn.close()
            flash("Giá và số lượng không được âm!", "error")
            return redirect(url_for("edit_book", id=id))

        valid_category = conn.execute("""
            SELECT id FROM categories WHERE id = ?
        """, (category_id,)).fetchone()

        if valid_category is None:
            conn.close()
            flash("Danh mục không tồn tại!", "error")
            return redirect(url_for("edit_book", id=id))

        conn.execute("""
            UPDATE books
            SET title = ?,
                author = ?,
                price = ?,
                quantity = ?,
                category_id = ?
            WHERE id = ?
        """, (
            title, author, price, quantity,
            category_id, id
        ))

        conn.commit()
        conn.close()

        flash("Cập nhật sách thành công!", "success")
        return redirect(url_for("books"))

    conn.close()

    return render_template(
        "book_form.html",
        book=book,
        categories=category_list
    )


@app.route("/books/delete/<int:id>", methods=["POST"])
def delete_book(id):
    conn = get_db_connection()

    conn.execute("""
        DELETE FROM books WHERE id = ?
    """, (id,))

    conn.commit()
    conn.close()

    flash("Xóa sách thành công!", "success")
    return redirect(url_for("books"))


# ==========================================
# 7. ERROR HANDLERS
# ==========================================

@app.errorhandler(404)
def page_not_found(error):
    return """
        <h1>404 - Không tìm thấy trang</h1>
        <a href="/">Quay về Dashboard</a>
    """, 404


# ==========================================
# 8. RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    init_db()

    print("=" * 45)
    print("BOOK MANAGER PRO")
    print("Database: SQLite")
    print("Status: Running")
    print("URL: http://127.0.0.1:5000")
    print("=" * 45)

    app.run(debug=True)
