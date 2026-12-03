
import sqlite3

DATABASE = "honeytokens.db"


def conectar():
    return sqlite3.connect(DATABASE)


def crear_base_datos():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            type TEXT NOT NULL,
            active INTEGER DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            scenario TEXT NOT NULL,
            system TEXT NOT NULL,
            ground_truth TEXT NOT NULL,
            start_time TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            code_entered TEXT NOT NULL,
            result TEXT NOT NULL,
            conventional_alert INTEGER DEFAULT 0,
            honeytoken_event INTEGER DEFAULT 0,
            FOREIGN KEY (session_id)
                REFERENCES sessions(session_id)
        )
    """)

    # Códigos promocionales ficticios
    codigos = [
        ("PROMO100", "valid"),
        ("PROMO200", "valid"),
        ("PROMO300", "valid"),
        ("DECOY001", "honeytoken"),
        ("DECOY002", "honeytoken")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO codes (code, type)
        VALUES (?, ?)
    """, codigos)

    conexion.commit()
    conexion.close()

    print("Base de datos y códigos de prueba preparados.")


if __name__ == "__main__":
    crear_base_datos()
