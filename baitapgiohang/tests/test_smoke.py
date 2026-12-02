from app import app
from extensions import db

def test_book_list():
    client = app.test_client()
    response = client.get("/books")
    assert response.status_code == 200
    assert "Nhà sách Sông Hương".encode() in response.data

def test_cart_empty():
    client = app.test_client()
    response = client.get("/cart")
    assert response.status_code == 200
