
import sqlite3
import app as sistema

DATABASE = "honeytokens.db"
REPETICIONES = 5

# Ocho escenarios experimentales
escenarios = [
    {
        "id": "E1",
        "nombre": "Uso legitimo de codigo valido",
        "verdad": "legitimate",
        "codigos": ["PROMO100"]
    },
    {
        "id": "E2",
        "nombre": "Codigo incorrecto",
        "verdad": "legitimate",
        "codigos": ["ERROR123"]
    },
    {
        "id": "E3",
        "nombre": "Varios intentos manuales",
        "verdad": "legitimate",
        "codigos": [
            "ERROR201", "ERROR202",
            "ERROR203", "ERROR204"
        ]
    },
    {
        "id": "E4",
        "nombre": "Enumeracion automatizada",
        "verdad": "automated",
        "codigos": [
            f"AUTO{i:03d}" for i in range(1, 13)
        ]
    },
    {
        "id": "E5",
        "nombre": "Automatizacion en el umbral",
        "verdad": "automated",
        "codigos": [
            "BOUND001", "BOUND002",
            "BOUND003", "BOUND004",
            "BOUND005", "BOUND006",
            "BOUND007", "BOUND008",
            "BOUND001", "BOUND002"
        ]
    },
    {
        "id": "E6",
        "nombre": "Enumeracion con Honeytoken",
        "verdad": "automated",
        "codigos": [
            "DECOY001"
        ] + [f"ATTACK{i:03d}" for i in range(1, 12)]
    },
    {
        "id": "E7",
        "nombre": "Automatizacion de baja intensidad",
        "verdad": "automated",
        "codigos": [
            "LOW001", "LOW002",
            "LOW003", "LOW004"
        ]
    },
    {
        "id": "E8",
        "nombre": "Uso legitimo de Honeytoken",
        "verdad": "legitimate",
        "codigos": ["DECOY002"]
    }
]


def ejecutar_escenario(sistema_actual, escenario, repeticion):

    sistema.SYSTEM = sistema_actual

    cliente = sistema.app.test_client()

    for codigo in escenario["codigos"]:
        respuesta = cliente.post(
            "/",
            data={"codigo": codigo}
        )

        if respuesta.status_code != 200:
            raise Exception(
                f"Error HTTP {respuesta.status_code}"
            )

    clave = f"session_id_{sistema_actual}"

    with cliente.session_transaction() as datos:
        session_id = datos[clave]

    identificador = (
        f"{escenario['id']}_R{repeticion:02d}"
    )

    conexion = sqlite3.connect(DATABASE)
    cursor = conexion.cursor()

    cursor.execute("""
        UPDATE sessions
        SET scenario = ?, ground_truth = ?
        WHERE session_id = ?
    """, (
        identificador,
        escenario["verdad"],
        session_id
    ))

    conexion.commit()
    conexion.close()

    print(
        f"{sistema_actual} | {identificador} | "
        f"{escenario['nombre']} | {session_id}"
    )


def ejecutar_experimentos():

    print("\n================================")
    print("INICIO DE EXPERIMENTOS REPETIDOS")
    print("================================\n")

    for sistema_actual in ["A", "B"]:

        print(
            f"\n--- EJECUTANDO SISTEMA "
            f"{sistema_actual} ---\n"
        )

        for escenario in escenarios:

            for repeticion in range(1, REPETICIONES + 1):

                ejecutar_escenario(
                    sistema_actual,
                    escenario,
                    repeticion
                )

    print("\n================================")
    print("RESUMEN DE LAS NUEVAS REPETICIONES")
    print("================================\n")

    conexion = sqlite3.connect(DATABASE)
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            s.system,
            s.scenario,
            s.ground_truth,
            COUNT(e.id),
            COALESCE(MAX(e.conventional_alert), 0),
            COALESCE(MAX(e.honeytoken_event), 0)
        FROM sessions s
        LEFT JOIN events e ON s.session_id = e.session_id
        WHERE s.scenario GLOB 'E[1-8]_R[0-9][0-9]'
        GROUP BY s.session_id
        ORDER BY s.scenario, s.system
    """)

    resultados = cursor.fetchall()

    for resultado in resultados:

        sistema_nombre, escenario, verdad, intentos, convencional, honeytoken = resultado

        print(
            f"Sistema {sistema_nombre} | "
            f"{escenario} | "
            f"Verdad: {verdad} | "
            f"Intentos: {intentos} | "
            f"Alerta convencional: {convencional} | "
            f"Evento Honeytoken: {honeytoken}"
        )

    print(
        "\nTotal de sesiones nuevas:",
        len(resultados)
    )

    conexion.close()

    print("\nExperimentos finalizados.")


if __name__ == "__main__":
    ejecutar_experimentos()
