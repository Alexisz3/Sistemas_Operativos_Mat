"""Biblioteca: sistema web para gestionar autores y libros.

Práctica Tarea 1 de Sistemas Operativos (Pablo Medardo Mora Piña).
Flask + SQLite. Configuración por variables de entorno:
  DATA_DIR        carpeta donde se guarda la base de datos (en el servidor: /var/lib/biblioteca)
  ADMIN_USER      usuario administrador
  ADMIN_PASSWORD  contraseña del administrador (nunca escrita en el código)
"""
import hmac
import os
import secrets
import sqlite3
from functools import wraps

from flask import (Flask, abort, flash, g, jsonify, redirect,
                   render_template, request, session, url_for)

DATA_DIR = os.environ.get("DATA_DIR", ".")
ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")
DB_PATH = os.path.join(DATA_DIR, "data.db")

app = Flask(__name__)


def cargar_secret_key():
    """La clave de sesión se guarda en DATA_DIR para que sea la misma en todos
    los workers de gunicorn y no se pierda al reiniciar."""
    os.makedirs(DATA_DIR, exist_ok=True)
    ruta = os.path.join(DATA_DIR, "secret_key")
    try:
        fd = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(secrets.token_hex(32))
    except FileExistsError:
        pass
    with open(ruta) as f:
        return f.read().strip()


app.secret_key = os.environ.get("SECRET_KEY") or cargar_secret_key()


# ---------------------------------------------------------------- base de datos

ESQUEMA = """
CREATE TABLE IF NOT EXISTS autores (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre  TEXT NOT NULL UNIQUE,
    pais    TEXT
);
CREATE TABLE IF NOT EXISTS libros (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    titulo      TEXT NOT NULL,
    autor_id    INTEGER NOT NULL REFERENCES autores(id) ON DELETE RESTRICT,
    anio        INTEGER,
    genero      TEXT,
    disponible  INTEGER NOT NULL DEFAULT 1
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def cerrar_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    os.makedirs(DATA_DIR, exist_ok=True)
    with sqlite3.connect(DB_PATH) as db:
        db.executescript(ESQUEMA)


init_db()


# ---------------------------------------------------------------- seguridad

def login_requerido(vista):
    @wraps(vista)
    def envuelta(*args, **kwargs):
        if not session.get("admin"):
            flash("Inicia sesión como administrador para hacer cambios.", "error")
            return redirect(url_for("login", next=request.path))
        return vista(*args, **kwargs)
    return envuelta


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


app.jinja_env.globals["csrf_token"] = csrf_token


@app.before_request
def verificar_csrf():
    if request.method == "POST":
        enviado = request.form.get("csrf", "")
        if not hmac.compare_digest(enviado, session.get("csrf", "")):
            abort(400, "Formulario caducado. Vuelve a intentarlo.")


@app.context_processor
def variables_globales():
    return {"es_admin": session.get("admin", False), "admin_user": ADMIN_USER}


# ---------------------------------------------------------------- rutas

@app.route("/api/health")
def health():
    return jsonify(ok=True)


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    sql = """SELECT l.*, a.nombre AS autor FROM libros l
             JOIN autores a ON a.id = l.autor_id"""
    params = ()
    if q:
        sql += " WHERE l.titulo LIKE ? OR a.nombre LIKE ? OR l.genero LIKE ?"
        params = (f"%{q}%",) * 3
    sql += " ORDER BY l.titulo COLLATE NOCASE"
    libros = get_db().execute(sql, params).fetchall()
    return render_template("index.html", libros=libros, q=q)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("usuario", "")
        clave = request.form.get("clave", "")
        if not ADMIN_PASSWORD:
            flash("El servidor no tiene ADMIN_PASSWORD configurada.", "error")
        elif hmac.compare_digest(usuario, ADMIN_USER) and hmac.compare_digest(clave, ADMIN_PASSWORD):
            session.clear()
            session["admin"] = True
            flash(f"Bienvenido, {ADMIN_USER}.", "ok")
            destino = request.args.get("next", "")
            if not destino.startswith("/") or destino.startswith("//"):
                destino = url_for("index")
            return redirect(destino)
        else:
            flash("Usuario o contraseña incorrectos.", "error")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("Sesión cerrada.", "ok")
    return redirect(url_for("index"))


# ---- libros (CRUD)

def leer_form_libro():
    datos = {
        "titulo": request.form.get("titulo", "").strip(),
        "autor_id": request.form.get("autor_id", "").strip(),
        "anio": request.form.get("anio", "").strip(),
        "genero": request.form.get("genero", "").strip(),
        "disponible": 1 if request.form.get("disponible") else 0,
    }
    errores = []
    if not datos["titulo"]:
        errores.append("El título es obligatorio.")
    if not datos["autor_id"].isdigit() or not get_db().execute(
            "SELECT 1 FROM autores WHERE id = ?", (datos["autor_id"],)).fetchone():
        errores.append("Elige un autor válido.")
    if datos["anio"]:
        if not datos["anio"].lstrip("-").isdigit() or not -3000 <= int(datos["anio"]) <= 2100:
            errores.append("El año no es válido.")
    if not errores:
        datos["anio"] = int(datos["anio"]) if datos["anio"] else None
    return datos, errores


def autores_lista():
    return get_db().execute("SELECT id, nombre FROM autores ORDER BY nombre COLLATE NOCASE").fetchall()


@app.route("/libros/nuevo", methods=["GET", "POST"])
@login_requerido
def libro_nuevo():
    if not autores_lista():
        flash("Primero registra al menos un autor.", "error")
        return redirect(url_for("autor_nuevo"))
    libro = {"disponible": 1}
    if request.method == "POST":
        libro, errores = leer_form_libro()
        if not errores:
            db = get_db()
            db.execute("""INSERT INTO libros (titulo, autor_id, anio, genero, disponible)
                          VALUES (:titulo, :autor_id, :anio, :genero, :disponible)""", libro)
            db.commit()
            flash(f"Libro «{libro['titulo']}» creado.", "ok")
            return redirect(url_for("index"))
        for e in errores:
            flash(e, "error")
    return render_template("libro_form.html", libro=libro, autores=autores_lista(), titulo_pagina="Nuevo libro")


def obtener_libro(libro_id):
    libro = get_db().execute("""SELECT l.*, a.nombre AS autor FROM libros l
                                JOIN autores a ON a.id = l.autor_id WHERE l.id = ?""", (libro_id,)).fetchone()
    if libro is None:
        abort(404)
    return libro


@app.route("/libros/<int:libro_id>")
def libro_ver(libro_id):
    return render_template("libro_ver.html", libro=obtener_libro(libro_id))


@app.route("/libros/<int:libro_id>/editar", methods=["GET", "POST"])
@login_requerido
def libro_editar(libro_id):
    libro = dict(obtener_libro(libro_id))
    if request.method == "POST":
        datos, errores = leer_form_libro()
        if not errores:
            datos["id"] = libro_id
            db = get_db()
            db.execute("""UPDATE libros SET titulo=:titulo, autor_id=:autor_id, anio=:anio,
                          genero=:genero, disponible=:disponible WHERE id=:id""", datos)
            db.commit()
            flash("Libro actualizado.", "ok")
            return redirect(url_for("libro_ver", libro_id=libro_id))
        for e in errores:
            flash(e, "error")
        libro.update(datos)
    return render_template("libro_form.html", libro=libro, autores=autores_lista(), titulo_pagina="Editar libro")


@app.route("/libros/<int:libro_id>/eliminar", methods=["POST"])
@login_requerido
def libro_eliminar(libro_id):
    libro = obtener_libro(libro_id)
    db = get_db()
    db.execute("DELETE FROM libros WHERE id = ?", (libro_id,))
    db.commit()
    flash(f"Libro «{libro['titulo']}» eliminado.", "ok")
    return redirect(url_for("index"))


# ---- autores (CRUD)

@app.route("/autores")
def autores():
    filas = get_db().execute("""SELECT a.*, COUNT(l.id) AS total FROM autores a
                                LEFT JOIN libros l ON l.autor_id = a.id
                                GROUP BY a.id ORDER BY a.nombre COLLATE NOCASE""").fetchall()
    return render_template("autores.html", autores=filas)


def guardar_autor(autor_id=None):
    nombre = request.form.get("nombre", "").strip()
    pais = request.form.get("pais", "").strip()
    if not nombre:
        flash("El nombre es obligatorio.", "error")
        return None
    db = get_db()
    try:
        if autor_id is None:
            db.execute("INSERT INTO autores (nombre, pais) VALUES (?, ?)", (nombre, pais))
        else:
            db.execute("UPDATE autores SET nombre = ?, pais = ? WHERE id = ?", (nombre, pais, autor_id))
        db.commit()
    except sqlite3.IntegrityError:
        flash("Ya existe un autor con ese nombre.", "error")
        return None
    return nombre


@app.route("/autores/nuevo", methods=["GET", "POST"])
@login_requerido
def autor_nuevo():
    autor = {"nombre": request.form.get("nombre", ""), "pais": request.form.get("pais", "")}
    if request.method == "POST":
        nombre = guardar_autor()
        if nombre:
            flash(f"Autor «{nombre}» creado.", "ok")
            return redirect(url_for("autores"))
    return render_template("autor_form.html", autor=autor, titulo_pagina="Nuevo autor")


@app.route("/autores/<int:autor_id>/editar", methods=["GET", "POST"])
@login_requerido
def autor_editar(autor_id):
    autor = get_db().execute("SELECT * FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if autor is None:
        abort(404)
    autor = dict(autor)
    if request.method == "POST":
        nombre = guardar_autor(autor_id)
        if nombre:
            flash("Autor actualizado.", "ok")
            return redirect(url_for("autores"))
        autor.update(nombre=request.form.get("nombre", ""), pais=request.form.get("pais", ""))
    return render_template("autor_form.html", autor=autor, titulo_pagina="Editar autor")


@app.route("/autores/<int:autor_id>/eliminar", methods=["POST"])
@login_requerido
def autor_eliminar(autor_id):
    db = get_db()
    try:
        cur = db.execute("DELETE FROM autores WHERE id = ?", (autor_id,))
        db.commit()
    except sqlite3.IntegrityError:
        flash("No se puede eliminar: el autor tiene libros registrados.", "error")
        return redirect(url_for("autores"))
    if cur.rowcount == 0:
        abort(404)
    flash("Autor eliminado.", "ok")
    return redirect(url_for("autores"))


@app.errorhandler(404)
def no_encontrado(_e):
    return render_template("error.html", mensaje="Página no encontrada."), 404


@app.errorhandler(400)
def peticion_invalida(e):
    return render_template("error.html", mensaje=e.description), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
