import os
import sqlite3
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash)
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge

app = Flask(__name__)
app.secret_key = "supersecretkey_change_me"
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXT = {"png", "jpg", "jpeg", "gif", "webp"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ADMIN_LOGIN = "admin"
ADMIN_PASSWORD = "admin123"
DB_PATH = "database.db"


def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=20)
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS content (key TEXT PRIMARY KEY, value TEXT)""")
    conn.commit()
    conn.close()

    defaults = {
        "index_title": "Добро пожаловать",
        "index_subtitle": "Визитка-резюме",
        "about_title": "Основная информация",
        "about_text": "Заполните текст в админке.",
        "hobbies_intro": "Мои увлечения",
        "hobby1_title": "Увлечение №1", "hobby1_text": "Описание появится здесь.",
        "hobby2_title": "Увлечение №2", "hobby2_text": "Описание появится здесь.",
        "hobby3_title": "Увлечение №3", "hobby3_text": "Описание появится здесь.",
        "hobby4_title": "Увлечение №4", "hobby4_text": "Описание появится здесь.",
        "hobby5_title": "Увлечение №5", "hobby5_text": "Описание появится здесь.",
        "thanks_text": "Спасибо за внимание!",
        "contacts_email": "kirill.kosuh@yandex.ru",
        "contacts_tg": "@selfreflection27",
        "contacts_city": "Партизанск",
        "about_img_maxw": "600",
    }
    for k, v in defaults.items():
        set_content(k, v, overwrite=False)


def get_content(key, default=""):
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT value FROM content WHERE key=?", (key,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else default


def set_content(key, value, overwrite=True):
    conn = get_db()
    c = conn.cursor()
    if overwrite:
        c.execute("INSERT OR REPLACE INTO content (key, value) VALUES (?, ?)", (key, value))
    else:
        c.execute("INSERT OR IGNORE INTO content (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()


def save_all_content(form_data):
    conn = get_db()
    c = conn.cursor()
    for key, value in form_data.items():
        if key.startswith("text_"):
            c.execute("INSERT OR REPLACE INTO content (key, value) VALUES (?, ?)",
                      (key[5:], value))
    conn.commit()
    conn.close()


def all_content():
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT key, value FROM content")
    data = dict(c.fetchall())
    conn.close()
    return data


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


def save_uploaded_file(file, key, add_img_suffix=True):
    """Сохраняет файл под постоянным именем и пишет в БД."""
    if file and file.filename and allowed_file(file.filename):
        ext = file.filename.rsplit(".", 1)[1].lower()
        filename = f"{key}.{ext}"
        path = os.path.join(app.config["UPLOAD_FOLDER"], secure_filename(filename))
        file.save(path)
        db_key = f"{key}_img" if add_img_suffix else key
        set_content(db_key, filename)


@app.errorhandler(RequestEntityTooLarge)
def handle_large_request(e):
    flash("Файл слишком большой.")
    return redirect(url_for("admin"))


@app.route("/")
def index():
    return render_template("index.html", title=get_content("index_title"),
                           subtitle=get_content("index_subtitle"),
                           avatar=get_content("avatar_img", "avatar.jpg"))


@app.route("/about")
def about():
    return render_template("about.html", title=get_content("about_title"),
                           text=get_content("about_text"),
                           img=get_content("about_img"),
                           maxw=get_content("about_img_maxw", "600"))


@app.route("/hobbies")
def hobbies():
    items = [{"num": i, "title": get_content(f"hobby{i}_title"),
              "img": get_content(f"hobby{i}_img")} for i in range(1, 6)]
    return render_template("hobbies.html", intro=get_content("hobbies_intro"), items=items)


@app.route("/hobby/<int:num>")
def hobby(num):
    if num < 1 or num > 5:
        return redirect(url_for("hobbies"))
    return render_template("hobby.html", num=num,
                           title=get_content(f"hobby{num}_title"),
                           text=get_content(f"hobby{num}_text"),
                           img1=get_content(f"hobby{num}_img1"),
                           img2=get_content(f"hobby{num}_img2"),
                           img3=get_content(f"hobby{num}_img3"))


@app.route("/thanks")
def thanks():
    return render_template("thanks.html", text=get_content("thanks_text"),
                           img=get_content("thanks_img"))


@app.route("/contacts")
def contacts():
    return render_template("contacts.html", email=get_content("contacts_email"),
                           tg=get_content("contacts_tg"), city=get_content("contacts_city"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["login"] == ADMIN_LOGIN and request.form["password"] == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("Неверный логин или пароль")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("index"))


@app.route("/admin", methods=["GET", "POST"])
@login_required
def admin():
    if request.method == "POST":
        save_all_content(request.form)

        # Поля обычных картинок: name="file_avatar", "file_about", "file_hobby1"...
        for key in request.files:
            file = request.files[key]
            if file and file.filename:
                if key.startswith("file_"):
                    raw = key[5:]  # например hobby1
                    if raw.startswith("hobby") and raw != "hobby":
                        # обложка увлечения
                        save_uploaded_file(file, raw, add_img_suffix=True)
                    else:
                        save_uploaded_file(file, raw, add_img_suffix=True)
                elif key.startswith("extra_"):
                    # extra_hobby1_img1
                    raw = key[6:]
                    save_uploaded_file(file, raw, add_img_suffix=False)

        flash("Сохранено")
        return redirect(url_for("admin"))

    data = all_content()
    return render_template("admin.html", data=data)

init_db()

if __name__ == "__main__":
    init_db()
    app.run(debug=True)