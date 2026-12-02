import re
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, TextAreaField, SelectField, SubmitField, FileField
from wtforms.validators import DataRequired, Length, NumberRange, Optional, Regexp, Email, ValidationError

class CheckoutForm(FlaskForm):
    customer_name = StringField("Họ tên", validators=[DataRequired(), Length(max=120)])
    phone = StringField("Số điện thoại", validators=[DataRequired(), Regexp(r"^0\d{9}$", message="Số điện thoại phải gồm 10 chữ số và bắt đầu bằng 0.")])
    email = StringField("Email", validators=[Optional(), Email(message="Email không đúng định dạng."), Length(max=120)])
    address = StringField("Địa chỉ giao hàng", validators=[DataRequired(), Length(max=255)])
    note = TextAreaField("Ghi chú", validators=[Optional(), Length(max=1000)])
    payment_method = SelectField("Thanh toán", choices=[("COD", "Tiền mặt khi nhận hàng"), ("BANK", "Chuyển khoản")], validators=[DataRequired()])
    submit = SubmitField("Xác nhận đặt hàng")

class BookForm(FlaskForm):
    title = StringField("Tên sách", validators=[DataRequired(), Length(max=180)])
    author = StringField("Tác giả", validators=[DataRequired(), Length(max=120)])
    category_id = SelectField("Danh mục", coerce=int, validators=[DataRequired()])
    publisher = StringField("Nhà xuất bản", validators=[Optional(), Length(max=120)])
    year = IntegerField("Năm xuất bản", validators=[Optional(), NumberRange(min=1900, max=2100)])
    price = IntegerField("Giá (đồng)", validators=[DataRequired(), NumberRange(min=1000)])
    stock = IntegerField("Tồn kho", validators=[DataRequired(), NumberRange(min=0)])
    description = TextAreaField("Mô tả", validators=[Optional()])
    cover = FileField("Ảnh bìa")
    submit = SubmitField("Lưu sách")

class CategoryForm(FlaskForm):
    name = StringField("Tên danh mục", validators=[DataRequired(), Length(max=100)])
    description = TextAreaField("Mô tả", validators=[Optional()])
    submit = SubmitField("Lưu danh mục")

class StatusForm(FlaskForm):
    status = SelectField("Trạng thái", choices=[
        ("Đang giao", "Đang giao"), ("Hoàn tất", "Hoàn tất"), ("Đã huỷ", "Đã huỷ")
    ], validators=[DataRequired()])
    submit = SubmitField("Cập nhật")
