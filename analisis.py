
import sqlite3

DATABASE = "honeytokens.db"

conexion = sqlite3.connect(DATABASE)
cursor = conexion.cursor()

cursor.execute("""
    SELECT
        s.system,
        s.scenario,
        s.ground_truth,
        MAX(e.conventional_alert),
        MAX(e.honeytoken_event)
    FROM sessions s
    JOIN events e ON s.session_id = e.session_id
    WHERE s.scenario GLOB 'E[1-8]_R[0-9][0-9]'
    GROUP BY s.session_id
    ORDER BY s.system, s.scenario
""")

registros = cursor.fetchall()
conexion.close()


def calcular_metricas(sesiones, usar_honeytoken=False):
    tp = fn = fp = tn = 0

    for verdad, convencional, honeytoken in sesiones:
        alerta = bool(convencional)

        if usar_honeytoken:
            alerta = alerta or bool(honeytoken)

        automatizada = verdad == "automated"

        if automatizada and alerta:
            tp += 1
        elif automatizada and not alerta:
            fn += 1
        elif not automatizada and alerta:
            fp += 1
        else:
            tn += 1

    total = tp + fn + fp + tn

    return {
        "TP": tp,
        "FN": fn,
        "FP": fp,
        "TN": tn,
        "Recall": tp / (tp + fn) if tp + fn else 0,
        "FPR": fp / (fp + tn) if fp + tn else 0,
        "Precision": tp / (tp + fp) if tp + fp else 0,
        "Accuracy": (tp + tn) / total if total else 0
    }


def porcentaje(valor):
    return f"{valor * 100:.2f}%"


sistemas = {}

for sistema in ["A", "B"]:
    sesiones = [
        (verdad, convencional, honeytoken)
        for nombre, escenario, verdad, convencional, honeytoken in registros
        if nombre == sistema
    ]

    sistemas[sistema] = calcular_metricas(sesiones)

sesiones_b = [
    (verdad, convencional, honeytoken)
    for nombre, escenario, verdad, convencional, honeytoken in registros
    if nombre == "B"
]

sistemas["B combinado"] = calcular_metricas(
    sesiones_b, usar_honeytoken=True
)

columnas = ["Métrica", "Sistema A", "Sistema B", "B combinado"]

filas = ["TP", "FN", "FP", "TN", "Recall", "FPR", "Precision", "Accuracy"]

datos = []

for metrica in filas:
    valores = []

    for sistema in ["A", "B", "B combinado"]:
        valor = sistemas[sistema][metrica]

        if metrica in ["Recall", "FPR", "Precision", "Accuracy"]:
            valores.append(porcentaje(valor))
        else:
            valores.append(str(valor))

    datos.append([metrica, *valores])

anchos = [15, 15, 15, 18]

print("\n" + "=" * 66)
print("       COMPARACION DE RESULTADOS EXPERIMENTALES")
print("                 80 SESIONES")
print("=" * 66)

print(
    f"{columnas[0]:<{anchos[0]}}"
    f"{columnas[1]:>{anchos[1]}}"
    f"{columnas[2]:>{anchos[2]}}"
    f"{columnas[3]:>{anchos[3]}}"
)

print("-" * 66)

for fila in datos:
    print(
        f"{fila[0]:<{anchos[0]}}"
        f"{fila[1]:>{anchos[1]}}"
        f"{fila[2]:>{anchos[2]}}"
        f"{fila[3]:>{anchos[3]}}"
    )

print("=" * 66)
print("A: Deteccion convencional")
print("B: Deteccion convencional + registro Honeytoken")
print("B combinado: Clasificacion por regla convencional OR Honeytoken")
print("=" * 66)
