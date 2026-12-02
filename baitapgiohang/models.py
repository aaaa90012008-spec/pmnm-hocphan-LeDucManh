from datetime import datetime
from extensions import db

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    description = db.Column(db.Text, default="")
    books = db.relationship("Book", back_populates="category")

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False, index=True)
    author = db.Column(db.String(120), nullable=False)
    publisher = db.Column(db.String(120), default="")
    year = db.Column(db.Integer)
    price = db.Column(db.Integer, nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    description = db.Column(db.Text, default="")
    cover_image = db.Column(db.String(255), default="")
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    category = db.relationship("Category", back_populates="books")
    order_items = db.relationship("OrderItem", back_populates="book")

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(10), nullable=False)
    email = db.Column(db.String(120), default="")
    address = db.Column(db.String(255), nullable=False)
    note = db.Column(db.Text, default="")
    payment_method = db.Column(db.String(30), nullable=False)
    subtotal = db.Column(db.Integer, nullable=False)
    shipping_fee = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(30), default="Chờ xác nhận", nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    items = db.relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    histories = db.relationship("OrderHistory", back_populates="order", cascade="all, delete-orphan")

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    book_id = db.Column(db.Integer, db.ForeignKey("book.id"), nullable=True)
    book_title = db.Column(db.String(180), nullable=False)
    unit_price = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    order = db.relationship("Order", back_populates="items")
    book = db.relationship("Book", back_populates="order_items")

class OrderHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    status = db.Column(db.String(30), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    order = db.relationship("Order", back_populates="histories")
