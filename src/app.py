"""
API для управления библиотекой книг.
Модуль разработан командой backend. Передан в QA для тестирования.
"""

from flask import Flask, jsonify, request

app = Flask(__name__)

# "База данных" в памяти
books = {}
next_id = 1


def _reset():
    """Сброс данных — используется в тестах."""
    global books, next_id
    books = {}
    next_id = 1


# ──────────────────────────────────────────
# GET /books — список всех книг
# ──────────────────────────────────────────
@app.route("/books", methods=["GET"])
def get_books():
    return jsonify(list(books.values())), 200


# ──────────────────────────────────────────
# GET /books/<id> — одна книга по ID
# ──────────────────────────────────────────
@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = books.get(book_id)
    if not book:
        return jsonify({"error": "Книга не найдена"}), 404
    return jsonify(book), 200


# ──────────────────────────────────────────
# POST /books — добавить книгу
# ──────────────────────────────────────────
@app.route("/books", methods=["POST"])
def create_book():
    global next_id
    data = request.get_json()

    if not data:
        return jsonify({"error": "Тело запроса не может быть пустым"}), 400

    title = data.get("title", "").strip()
    author = data.get("author", "").strip()
    year = data.get("year")

    if not title:
        return jsonify({"error": "Поле title обязательно"}), 400
    if not author:
        return jsonify({"error": "Поле author обязательно"}), 400
    if year is not None:
        if not isinstance(year, int) or year < 0 or year > 2100:
            return jsonify({"error": "Поле year должно быть числом от 0 до 2100"}), 400

    book = {
        "id": next_id,
        "title": title,
        "author": author,
        "year": year,
    }
    books[next_id] = book
    next_id += 1

    return jsonify(book), 201


# ──────────────────────────────────────────
# PUT /books/<id> — обновить книгу
# ──────────────────────────────────────────
@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    book = books.get(book_id)
    if not book:
        return jsonify({"error": "Книга не найдена"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Тело запроса не может быть пустым"}), 400

    if "title" in data:
        title = data["title"].strip()
        if not title:
            return jsonify({"error": "Поле title не может быть пустым"}), 400
        book["title"] = title

    if "author" in data:
        author = data["author"].strip()
        if not author:
            return jsonify({"error": "Поле author не может быть пустым"}), 400
        book["author"] = author

    if "year" in data:
        year = data["year"]
        if not isinstance(year, int) or year < 0 or year > 2100:
            return jsonify({"error": "Поле year должно быть числом от 0 до 2100"}), 400
        book["year"] = year

    return jsonify(book), 200


# ──────────────────────────────────────────
# DELETE /books/<id> — удалить книгу
# ──────────────────────────────────────────
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    book = books.pop(book_id, None)
    if not book:
        return jsonify({"error": "Книга не найдена"}), 404
    return jsonify({"message": "Книга удалена"}), 200


if __name__ == "__main__":
    app.run(debug=True)
