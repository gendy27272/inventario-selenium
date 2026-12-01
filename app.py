import math
import os
import sqlite3
from functools import wraps

from flask import Flask, flash, redirect, render_template_string, request, session, url_for
from jinja2 import DictLoader

app = Flask(__name__)
app.secret_key = "clave-secreta-inventario"

DB = os.environ.get("INVENTARIO_DB", "inventario.db")
USUARIO = "admin"
CLAVE = "admin123"

PLANTILLAS = {
    "base.html": """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Inventario</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 800px; margin: 30px auto; padding: 0 15px; }
    header { display: flex; justify-content: space-between; align-items: center;
             border-bottom: 2px solid #333; margin-bottom: 20px; }
    table { border-collapse: collapse; width: 100%; margin-top: 15px; }
    th, td { border: 1px solid #999; padding: 8px; text-align: left; }
    th { background: #eee; }
    label { display: block; margin-top: 10px; }
    input { padding: 6px; width: 250px; }
    button, .boton { padding: 7px 14px; margin-top: 12px; cursor: pointer; }
    .mensaje { padding: 10px; margin: 10px 0; border-radius: 4px; }
    .exito { background: #d4edda; color: #155724; }
    .error { background: #f8d7da; color: #721c24; }
    form.inline { display: inline; }
  </style>
</head>
<body>
  <header>
    <h1>Inventario</h1>
    {% if session.get('usuario') %}
      <div>
        <span id="usuario-actual">{{ session['usuario'] }}</span> |
        <a id="btn-logout" href="{{ url_for('logout') }}">Cerrar sesión</a>
      </div>
    {% endif %}
  </header>

  {% with mensajes = get_flashed_messages() %}
    {% for m in mensajes %}
      <div id="mensaje-exito" class="mensaje exito">{{ m }}</div>
    {% endfor %}
  {% endwith %}
  {% if error %}
    <div id="mensaje-error" class="mensaje error">{{ error }}</div>
  {% endif %}

  {% block contenido %}{% endblock %}
</body>
</html>
""",
    "login.html": """
{% extends "base.html" %}
{% block contenido %}
  <h2>Iniciar sesión</h2>
  <form method="post" action="{{ url_for('login') }}" novalidate>
    <label>Usuario
      <input type="text" id="username" name="username">
    </label>
    <label>Contraseña
      <input type="password" id="password" name="password">
    </label>
    <button type="submit" id="btn-login">Entrar</button>
  </form>
{% endblock %}
""",
    "lista.html": """
{% extends "base.html" %}
{% block contenido %}
  <h2>Productos</h2>
  <a id="link-nuevo" class="boton" href="{{ url_for('nuevo') }}">+ Nuevo producto</a>
  {% if productos %}
    <table id="tabla-productos">
      <thead>
        <tr><th>Nombre</th><th>Cantidad</th><th>Precio</th><th>Acciones</th></tr>
      </thead>
      <tbody>
        {% for p in productos %}
        <tr>
          <td class="col-nombre">{{ p['nombre'] }}</td>
          <td class="col-cantidad">{{ p['cantidad'] }}</td>
          <td class="col-precio">{{ '%.2f'|format(p['precio']) }}</td>
          <td>
            <a id="editar-{{ p['id'] }}" href="{{ url_for('editar', id=p['id']) }}">Editar</a>
            <form class="inline" method="post" action="{{ url_for('eliminar', id=p['id']) }}">
              <button type="submit" id="eliminar-{{ p['id'] }}">Eliminar</button>
            </form>
          </td>
        </tr>
        {% endfor %}
      </tbody>
    </table>
  {% else %}
    <p id="sin-productos">No hay productos registrados.</p>
  {% endif %}
{% endblock %}
""",
    "formulario.html": """
{% extends "base.html" %}
{% block contenido %}
  <h2 id="titulo-form">{{ titulo }}</h2>
  <form method="post" novalidate>
    <label>Nombre
      <input type="text" id="nombre" name="nombre" value="{{ datos.nombre }}">
    </label>
    <label>Cantidad
      <input type="text" id="cantidad" name="cantidad" value="{{ datos.cantidad }}">
    </label>
    <label>Precio
      <input type="text" id="precio" name="precio" value="{{ datos.precio }}">
    </label>
    <button type="submit" id="btn-guardar">Guardar</button>
    <a id="btn-cancelar" href="{{ url_for('inicio') }}">Cancelar</a>
  </form>
{% endblock %}
""",
}
app.jinja_loader = DictLoader(PLANTILLAS)


def consultar(sql, params=()):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    filas = conn.execute(sql, params).fetchall()
    conn.close()
    return filas


def modificar(sql, params=()):
    conn = sqlite3.connect(DB)
    conn.execute(sql, params)
    conn.commit()
    conn.close()


def iniciar_db():
    modificar(
        """CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            cantidad INTEGER NOT NULL,
            precio REAL NOT NULL
        )"""
    )


def login_requerido(f):
    @wraps(f)
    def envoltura(*args, **kwargs):
        if not session.get("usuario"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return envoltura


def validar(nombre, cantidad, precio):
    errores = []
    nombre = nombre.strip()
    if not nombre:
        errores.append("El nombre es obligatorio.")
    elif len(nombre) > 50:
        errores.append("El nombre no puede tener más de 50 caracteres.")

    cant = None
    try:
        cant = int(cantidad.strip())
        if cant < 0 or cant > 10000:
            errores.append("La cantidad debe estar entre 0 y 10000.")
    except ValueError:
        errores.append("La cantidad debe ser un número entero.")

    prec = None
    try:
        prec = float(precio.strip())
        if not math.isfinite(prec) or prec <= 0 or prec > 1000000:
            errores.append("El precio debe ser mayor que 0 y no más de 1000000.")
    except ValueError:
        errores.append("El precio debe ser un número.")

    return nombre, cant, prec, " ".join(errores)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = request.form.get("username", "").strip()
        clave = request.form.get("password", "")
        if usuario == USUARIO and clave == CLAVE:
            session["usuario"] = usuario
            return redirect(url_for("inicio"))
        return render_template_string(
            PLANTILLAS["login.html"], error="Usuario o contraseña incorrectos."
        )
    return render_template_string(PLANTILLAS["login.html"], error=None)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_requerido
def inicio():
    productos = consultar("SELECT * FROM productos ORDER BY id")
    return render_template_string(PLANTILLAS["lista.html"], productos=productos, error=None)


@app.route("/productos/nuevo", methods=["GET", "POST"])
@login_requerido
def nuevo():
    datos = {"nombre": "", "cantidad": "", "precio": ""}
    error = None
    if request.method == "POST":
        datos = {
            "nombre": request.form.get("nombre", ""),
            "cantidad": request.form.get("cantidad", ""),
            "precio": request.form.get("precio", ""),
        }
        nombre, cant, prec, error = validar(**datos)
        if not error:
            modificar(
                "INSERT INTO productos (nombre, cantidad, precio) VALUES (?, ?, ?)",
                (nombre, cant, prec),
            )
            flash("Producto creado correctamente.")
            return redirect(url_for("inicio"))
    return render_template_string(
        PLANTILLAS["formulario.html"], titulo="Nuevo producto", datos=datos, error=error
    )


@app.route("/productos/<int:id>/editar", methods=["GET", "POST"])
@login_requerido
def editar(id):
    filas = consultar("SELECT * FROM productos WHERE id = ?", (id,))
    if not filas:
        return redirect(url_for("inicio"))
    p = filas[0]
    datos = {"nombre": p["nombre"], "cantidad": p["cantidad"], "precio": p["precio"]}
    error = None
    if request.method == "POST":
        datos = {
            "nombre": request.form.get("nombre", ""),
            "cantidad": request.form.get("cantidad", ""),
            "precio": request.form.get("precio", ""),
        }
        nombre, cant, prec, error = validar(**datos)
        if not error:
            modificar(
                "UPDATE productos SET nombre = ?, cantidad = ?, precio = ? WHERE id = ?",
                (nombre, cant, prec, id),
            )
            flash("Producto actualizado correctamente.")
            return redirect(url_for("inicio"))
    return render_template_string(
        PLANTILLAS["formulario.html"], titulo="Editar producto", datos=datos, error=error
    )


@app.route("/productos/<int:id>/eliminar", methods=["POST"])
@login_requerido
def eliminar(id):
    modificar("DELETE FROM productos WHERE id = ?", (id,))
    flash("Producto eliminado correctamente.")
    return redirect(url_for("inicio"))


if __name__ == "__main__":
    iniciar_db()
    app.run(host="127.0.0.1", port=int(os.environ.get("PUERTO", 5000)), debug=False)