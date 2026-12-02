from extensions import db
from models import Category, Book

def seed_data():
    if Category.query.first():
        return
    categories = [
        Category(name="Lập trình", description="Sách lập trình và phát triển phần mềm"),
        Category(name="Cơ sở dữ liệu", description="Cơ sở dữ liệu và SQL"),
        Category(name="Công cụ", description="Công cụ và kỹ năng lập trình"),
        Category(name="Mạng", description="Mạng máy tính"),
        Category(name="Kỹ năng lập trình", description="Tư duy và kỹ năng"),
        Category(name="Thiết kế", description="Thiết kế phần mềm và giao diện"),
    ]
    db.session.add_all(categories)
    db.session.flush()
    data = [
        ("Lập trình Python cơ bản", "Nguyễn Văn A", "Đại học Huế", 2024, 95000, 30, 0, "Giáo trình Python dành cho người mới bắt đầu."),
        ("Giáo trình Flask", "Miguel Grinberg", "O'Reilly", 2023, 120000, 20, 0, "Xây dựng ứng dụng web với Flask."),
        ("Cơ sở dữ liệu", "Trần Văn B", "Giáo dục", 2022, 85000, 0, 1, "Kiến thức nền tảng về cơ sở dữ liệu."),
        ("Pro Git", "Scott Chacon", "Apress", 2021, 150000, 15, 2, "Quản lý mã nguồn với Git."),
        ("Mạng máy tính", "Lê Văn C", "Khoa học", 2022, 110000, 12, 3, "Nhập môn mạng máy tính."),
        ("Clean Code", "Robert C. Martin", "Prentice Hall", 2008, 180000, 5, 4, "Các nguyên tắc viết mã sạch."),
    ]
    for title, author, publisher, year, price, stock, cat, desc in data:
        db.session.add(Book(title=title, author=author, publisher=publisher, year=year,
                            price=price, stock=stock, category=categories[cat], description=desc))
    db.session.commit()
