
from flask import Flask, request, session, render_template, redirect, url_for
import sqlite3
import uuid
from datetime import datetime, timezone, timedelta

app = Flask(__name__)
app.secret_key = "clave_experimental_local"

DATABASE = "honeytokens.db"

# Sistema predeterminado
# Se conserva para compatibilidad con experimentos.py
SYSTEM = "B"

MAX_REQUESTS = 10
MAX_DISTINCT_CODES = 8
WINDOW_SECONDS = 60


def obtener_sistema_actual():
    """Obtiene el sistema seleccionado en el navegador."""
    return session.get("sistema_actual", SYSTEM)


def conectar():
    conexion = sqlite3.connect(DATABASE)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def detectar_comportamiento(cursor, session_id, ahora):
    limite = ahora - timedelta(seconds=WINDOW_SECONDS)
    limite_texto = limite.isoformat()

    cursor.execute("""
        SELECT COUNT(*), COUNT(DISTINCT code_entered)
        FROM events
        WHERE session_id = ? AND timestamp >= ?
    """, (session_id, limite_texto))

    total, diferentes = cursor.fetchone()

    reglas = []

    if total > MAX_REQUESTS:
        reglas.append("A1: exceso de solicitudes")

    if diferentes > MAX_DISTINCT_CODES:
        reglas.append("A2: exceso de códigos diferentes")

    return reglas


def obtener_estado(session_id):
    """Obtiene estadísticas de la sesión actual para el panel."""

    if not session_id:
        return {
            "intentos": 0,
            "alertas_convencionales": 0,
            "eventos_honeytoken": 0,
            "eventos": []
        }

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            COALESCE(SUM(conventional_alert), 0),
            COALESCE(SUM(honeytoken_event), 0)
        FROM events
        WHERE session_id = ?
    """, (session_id,))

    intentos, alertas, honeytokens = cursor.fetchone()

    cursor.execute("""
        SELECT timestamp, code_entered, result,
               conventional_alert, honeytoken_event
        FROM events
        WHERE session_id = ?
        ORDER BY id DESC
        LIMIT 8
    """, (session_id,))

    eventos = cursor.fetchall()
    conexion.close()

    return {
        "intentos": intentos,
        "alertas_convencionales": alertas,
        "eventos_honeytoken": honeytokens,
        "eventos": eventos
    }


@app.route("/seleccionar-sistema", methods=["POST"])
def seleccionar_sistema():
    """Permite cambiar entre el Sistema A y el Sistema B."""

    sistema = request.form.get("sistema", "").upper()

    if sistema in ("A", "B"):
        session["sistema_actual"] = sistema

    return redirect(url_for("inicio"))


@app.route("/", methods=["GET", "POST"])
def inicio():
    mensaje = ""
    mensaje_tipo = ""

    SYSTEM_ACTUAL = obtener_sistema_actual()

    if request.method == "POST":
        codigo = request.form.get("codigo", "").strip().upper()

        if not codigo:
            mensaje = "Por favor, ingrese un código."
            mensaje_tipo = "error"

        else:
            clave_sesion = f"session_id_{SYSTEM_ACTUAL}"

            if clave_sesion not in session:
                session[clave_sesion] = str(uuid.uuid4())

            session_id = session[clave_sesion]
            ahora = datetime.now(timezone.utc)

            conexion = conectar()
            cursor = conexion.cursor()

            cursor.execute("""
                SELECT type
                FROM codes
                WHERE code = ? AND active = 1
            """, (codigo,))

            resultado = cursor.fetchone()
            honeytoken_event = 0

            if resultado and resultado[0] == "valid":
                estado = "valid"
                mensaje = "Código válido. Descuento aplicado."
                mensaje_tipo = "success"

            else:
                estado = "invalid"
                mensaje = "Código inválido o inexistente."
                mensaje_tipo = "error"

                if (
                    SYSTEM_ACTUAL == "B"
                    and resultado
                    and resultado[0] == "honeytoken"
                ):
                    honeytoken_event = 1

            cursor.execute("""
                INSERT OR IGNORE INTO sessions
                (session_id, scenario, system, ground_truth, start_time)
                VALUES (?, ?, ?, ?, ?)
            """, (
                session_id,
                "manual",
                SYSTEM_ACTUAL,
                "unknown",
                ahora.isoformat()
            ))

            cursor.execute("""
                INSERT INTO events
                (session_id, timestamp, code_entered, result,
                 conventional_alert, honeytoken_event)
                VALUES (?, ?, ?, ?, 0, ?)
            """, (
                session_id,
                ahora.isoformat(),
                codigo,
                estado,
                honeytoken_event
            ))

            event_id = cursor.lastrowid

            reglas = detectar_comportamiento(
                cursor, session_id, ahora
            )

            alerta_convencional = 1 if reglas else 0

            cursor.execute("""
                UPDATE events
                SET conventional_alert = ?
                WHERE id = ?
            """, (alerta_convencional, event_id))

            conexion.commit()
            conexion.close()

            if honeytoken_event:
                print("\n¡ALERTA HONEYTOKEN!")
                print("Se ha utilizado un código señuelo.")
                print("Sistema:", SYSTEM_ACTUAL)
                print("Sesión:", session_id)

            if reglas:
                print("\n¡ALERTA CONVENCIONAL!")
                for regla in reglas:
                    print("-", regla)
                print("Sistema:", SYSTEM_ACTUAL)
                print("Sesión:", session_id)

    clave_sesion = f"session_id_{SYSTEM_ACTUAL}"
    session_id = session.get(clave_sesion)
    datos = obtener_estado(session_id)

    return render_template(
        "index.html",
        mensaje=mensaje,
        mensaje_tipo=mensaje_tipo,
        sistema=SYSTEM_ACTUAL,
        intentos=datos["intentos"]
    )


@app.route("/monitor")
def monitor():
    SYSTEM_ACTUAL = obtener_sistema_actual()

    clave_sesion = f"session_id_{SYSTEM_ACTUAL}"
    session_id = session.get(clave_sesion)
    datos = obtener_estado(session_id)

    return render_template(
        "monitor.html",
        sistema=SYSTEM_ACTUAL,
        session_id=session_id,
        datos=datos
    )


if __name__ == "__main__":
    app.run(debug=True)
