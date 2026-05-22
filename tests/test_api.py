import pytest
from src.app import app, _reset


# ──────────────────────────────────────────
# FIXTURE — тестовый клиент Flask
# ──────────────────────────────────────────
@pytest.fixture
def client():
    """
    Создаёт тестовый клиент Flask.
    Перед каждым тестом сбрасывает базу данных.
    """
    app.config["TESTING"] = True
    _reset()
    with app.test_client() as client:
        yield client

@pytest.fixture
def book():
    return {
        "title": "Мастер и Маргарита",
        "author": "Булгаков",
        "year": 1967
        }


def test_get_all_books_empty_returns_200_and_empty_list(client):
    """Пустой список книг возвращает [] и статус 200"""
    response = client.get("/books")
    data = response.get_json()
    assert response.status_code == 200
    assert data == []


def test_get_all_books_after_creation_returns_non_empty_list(client, book):
    """После добавления книги список не пустой"""
    response = client.post("/books", json=book)
    assert response.status_code == 201
    books = client.get("/books").get_json()
    assert len(books) == 1


def test_get_book_by_id_returns_200_and_correct_data(client, book):
    """Получить существующую книгу — статус 200, данные совпадают"""
    client.post("/books", json=book)
    response = client.get("/books/1")
    data = response.get_json()

    assert response.status_code == 200
    assert data["title"] == book["title"]
    assert data["author"] == book["author"]
    assert data["year"] == book["year"]


def test_get_nonexistent_book_returns_404(client):
    """Получить несуществующую книгу — статус 404"""
    response = client.get("/books/999")

    assert response.status_code == 404


def test_create_book_with_all_fields_returns_201_and_book_data(client, book):
    """Создать книгу со всеми полями — статус 201, книга возвращается"""
    response = client.post("/books", json=book)
    data = client.get("/books/1").get_json()

    assert response.status_code == 201
    assert data["title"] == book["title"]
    assert data["author"] == book["author"]
    assert data["year"] == book["year"]


def test_create_book_without_year_returns_201_and_year_is_none(client):
    """Создать книгу без поля year — статус 201, year равен None"""
    book = {
        "title": "Мастер и Маргарита",
        "author": "Булгаков"
        }
    response = client.post("/books", json=book)

    assert response.status_code == 201
    assert response.get_json()["year"] is None


def test_create_book_missing_title_returns_400(client):
    """Создать книгу без title — статус 400"""
    book = {
        "author": "Булгаков",
        "year": 1967
        }
    response = client.post("/books", json=book)

    assert response.status_code == 400


def test_create_book_missing_author_returns_400(client):
    """Создать книгу без author — статус 400"""
    book = {
        "title": "Мастер и Маргарита",
        "year": 1967
        }
    response = client.post("/books", json=book)

    assert response.status_code == 400


def test_create_book_empty_title_returns_400(client):
    """Создать книгу с пустым title — статус 400"""
    book = {
        "title": "",
        "year": 1967
        }
    response = client.post("/books", json=book)

    assert response.status_code == 400


def test_create_book_string_year_returns_400(client):
    """Создать книгу с некорректным year (строка) — статус 400"""
    book = {
        "title": "Мастер и Маргарита",
        "author": "Булгаков",
        "year": "nineteen sixty seven"
        }
    response = client.post("/books", json=book)

    assert response.status_code == 400


def test_create_book_year_greater_than_2100_returns_400(client):
    """Создать книгу с year больше 2100 — статус 400"""
    book = {
        "title": "Мастер и Маргарита",
        "author": "Булгаков",
        "year": 2200
        }
    response = client.post("/books", json=book)

    assert response.status_code == 400


def test_create_book_negative_year_returns_400(client):
    """Создать книгу с отрицательным year — статус 400"""
    book = {
        "title": "Мастер и Маргарита",
        "author": "Булгаков",
        "year": -100
        }
    response = client.post("/books", json=book)

    assert response.status_code == 400


def test_create_book_empty_body_returns_400(client):
    """Отправить пустое тело запроса — статус 400"""
    response = client.post("/books", json={})

    assert response.status_code == 400


def test_book_gets_auto_id(client, book):
    """ID у новой книги присваивается автоматически"""
    client.post("/books", json=book)
    response = client.get("/books").get_json()

    assert response[0]["id"] == 1


def test_create_multiple_books_generates_unique_ids(client):
    """Две книги получают разные ID"""
    book1 = {
        "title": "Мастер и Маргарита",
        "author": "Булгаков",
        "year": 1967
    }
    book2 = {
        "title": "Война и мир",
        "author": "Толстой",
        "year": 1869
    }
    client.post("/books", json=book1)
    client.post("/books", json=book2)
    response = client.get("/books").get_json()

    assert response[0]["id"] == 1
    assert response[1]["id"] == 2


def test_update_book_title_returns_200_and_updates_successfully(client, book):
    """	Обновить title — статус 200, title изменился"""
    client.post("/books", json=book)
    book["title"] = "Война и мир"
    response = client.put("/books/1", json=book)

    assert response.get_json() == {
        "id": 1,
        "title": "Война и мир",
        "author": "Булгаков",
        "year": 1967
        }


def test_update_book_author_returns_200_and_updates_successfully(client, book):
    """	Обновить author — статус 200, author изменился"""
    client.post("/books", json=book)
    book["author"] = "Толстой"
    response = client.put("/books/1", json=book)

    assert response.get_json() == {
        "id": 1,
        "title": "Мастер и Маргарита",
        "author": "Толстой",
        "year": 1967
        }


def test_update_book_year_returns_200_and_updates_successfully(client, book):
    """	Обновить year — статус 200, year изменился"""
    client.post("/books", json=book)
    book["year"] = 1968
    response = client.put("/books/1", json=book)

    assert response.get_json() == {
        "id": 1,
        "title": "Мастер и Маргарита",
        "author": "Булгаков",
        "year": 1968
        }


def test_update_nonexistent_book_returns_404(client, book):
    """Обновить несуществующую книгу — статус 404"""
    response = client.put("/books/999", json=book)

    assert response.status_code == 404
    

def test_update_book_empty_title_returns_400(client, book):
    """Обновить книгу с пустым title — статус 400"""
    client.post("/books", json=book)
    book["title"] = ""
    response = client.put("/books/1", json=book)

    assert response.status_code == 400


def test_delete_book_returns_200(client, book):
    """Удалить существующую книгу — статус 200"""
    client.post("/books", json=book)
    response = client.delete("/books/1")

    assert response.status_code == 200


def test_get_deleted_book_returns_404(client, book):
    """После удаления книга недоступна — статус 404"""
    client.post("/books", json=book)
    client.delete("/books/1")
    response = client.get("/books/1")

    assert response.status_code == 404


def test_delete_nonexistent_book_returns_404(client):
    """Удалить несуществующую книгу — статус 404"""
    response = client.delete("/books/999")

    assert response.status_code == 404


def test_book_full_lifecycle_scenario(client, book):
    """Полный сценарий: создать → получить → обновить → удалить"""
    client.post("/books", json=book)
    response = client.get("/books/1")

    assert response.status_code == 200

    updated_book = {
        "title": "Война и мир",
        "author": "Толстой",
        "year": 1869
    }

    response = client.put("/books/1", json=updated_book)

    assert response.status_code == 200

    response = client.delete("/books/1")

    assert response.status_code == 200


def test_get_all_books_returns_empty_after_deleting_all_books(client, book):
    """После удаления всех книг список снова пустой"""
    client.post("/books", json=book)
    client.delete("/books/1")
    response = client.get("/books")

    assert response.status_code == 200
    assert response.get_json() == []