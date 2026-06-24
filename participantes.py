from flask import Flask, request, render_template_string, send_file
import sqlite3
import pandas as pd
from datetime import datetime
import os

app = Flask(__name__)

# ===================================
# CREAR BASE DE DATOS
# ===================================

def crear_bd():
    conn = sqlite3.connect("participantes.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS participantes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        nequi TEXT NOT NULL UNIQUE,
        fecha TEXT
    )
    """)

    conn.commit()
    conn.close()

crear_bd()

# ===================================
# FORMULARIO
# ===================================

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Registro Fondo Solidario</title>

    <style>

        body{
            font-family: Arial;
            text-align:center;
            margin-top:50px;
        }

        input{
            width:250px;
            padding:10px;
            margin:10px;
        }

        button{
            padding:10px 20px;
            cursor:pointer;
        }

    </style>

</head>
<body>

<h1>Fondo Solidario</h1>

<h3>Registro de Participantes</h3>

<form method="POST">

    <input
        type="text"
        name="nombre"
        placeholder="Nombre completo"
        required
    >

    <br>

    <input
        type="text"
        name="nequi"
        placeholder="Número Nequi"
        required
    >

    <br>

    <button type="submit">
        Registrarme
    </button>

</form>

</body>
</html>
"""

# ===================================
# REGISTRO
# ===================================

@app.route("/", methods=["GET", "POST"])
def registro():

    if request.method == "POST":

        nombre = request.form["nombre"].strip()
        nequi = request.form["nequi"].strip()

        conn = sqlite3.connect("participantes.db")
        cursor = conn.cursor()

        try:

            cursor.execute("""
            INSERT INTO participantes
            (nombre, nequi, fecha)
            VALUES (?, ?, ?)
            """, (
                nombre,
                nequi,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))

            conn.commit()

            conn.close()

            return """
            <h2>✅ Registro exitoso</h2>

            <a href='/'>
                Registrar otro participante
            </a>
            """

        except sqlite3.IntegrityError:

            conn.close()

            return """
            <h2>⚠️ Este número de Nequi ya está registrado</h2>

            <a href='/'>
                Volver
            </a>
            """

    return render_template_string(HTML)

# ===================================
# PANEL ADMINISTRADOR
# ===================================

@app.route("/admin_fondo_2026")
def admin():

    conn = sqlite3.connect("participantes.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM participantes"
    )

    total = cursor.fetchone()[0]

    conn.close()

    return f"""
    <html>

    <body style="font-family:Arial;text-align:center;margin-top:50px;">

        <h1>Panel Administrador</h1>

        <h2>Total participantes: {total}</h2>

        <br>

        <a href="/descargar">

            <button
                style="
                padding:12px;
                font-size:16px;
                "
            >
                Descargar Excel
            </button>

        </a>

    </body>

    </html>
    """

# ===================================
# DESCARGAR EXCEL
# ===================================

@app.route("/descargar")
def descargar():

    conn = sqlite3.connect("participantes.db")

    df = pd.read_sql_query(
        "SELECT * FROM participantes",
        conn
    )

    conn.close()

    archivo_excel = "participantes.xlsx"

    df.to_excel(
        archivo_excel,
        index=False
    )

    return send_file(
        archivo_excel,
        as_attachment=True
    )

# ===================================
# EJECUTAR
# ===================================

if __name__ == "__main__":
    app.run(debug=True)

    