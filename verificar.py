
import sqlite3
import csv

DATABASE = "honeytokens.db"

conexion = sqlite3.connect(DATABASE)
cursor = conexion.cursor()

consulta = """
SELECT
    s.system,
    s.scenario,
    s.ground_truth,
    s.session_id,
    COUNT(e.id) AS intentos,
    COALESCE(MAX(e.conventional_alert), 0) AS alerta_convencional,
    COALESCE(MAX(e.honeytoken_event), 0) AS evento_honeytoken
FROM sessions s
LEFT JOIN events e ON s.session_id = e.session_id
WHERE s.scenario GLOB 'E[1-8]_R[0-9][0-9]'
GROUP BY
    s.session_id,
    s.system,
    s.scenario,
    s.ground_truth
ORDER BY
    s.scenario,
    s.system;
"""

cursor.execute(consulta)
registros = cursor.fetchall()

encabezados = [
    "Sistema",
    "Escenario",
    "Verdad experimental",
    "ID de sesión",
    "Intentos",
    "Alerta convencional",
    "Evento Honeytoken"
]

with open(
    "resultados_experimentos.csv",
    "w",
    newline="",
    encoding="utf-8-sig"
) as archivo:
    escritor = csv.writer(archivo)
    escritor.writerow(encabezados)
    escritor.writerows(registros)

print("\n--- RESULTADOS EXPERIMENTALES ---\n")
print("Total de sesiones exportadas:", len(registros))
print("Sistema A:", sum(1 for r in registros if r[0] == "A"))
print("Sistema B:", sum(1 for r in registros if r[0] == "B"))
print("Archivo generado: resultados_experimentos.csv")

conexion.close()
