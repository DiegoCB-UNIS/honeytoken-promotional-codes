# Evaluación de Honeytokens para la detección de enumeración automatizada de códigos promocionales

## Descripción del proyecto

Este proyecto implementa una aplicación web simulada para evaluar el uso de Honeytokens como mecanismo complementario para detectar intentos de enumeración automatizada de códigos promocionales.

La evaluación compara dos configuraciones:

- **Sistema A:** utiliza mecanismos convencionales de detección basados en el comportamiento de las solicitudes.
- **Sistema B:** utiliza los mismos mecanismos convencionales que el Sistema A e incorpora códigos señuelo (Honeytokens) para generar eventos de seguridad cuando son utilizados.

El proyecto se desarrolló con Python, Flask y SQLite.

## Objetivo

Evaluar en qué medida la incorporación de Honeytokens a un mecanismo convencional de detección basado en el comportamiento mejora la identificación de intentos de enumeración automatizada de códigos promocionales, considerando también el impacto sobre los falsos positivos.

## Tecnologías utilizadas

- Python
- Flask
- SQLite
- HTML y CSS
- Git y GitHub

## Mecanismos de detección

La detección convencional utiliza dos condiciones dentro de una ventana temporal de 60 segundos:

- Más de 10 solicitudes por sesión.
- Más de 8 códigos diferentes por sesión.

Cuando se cumple alguna de estas condiciones, se genera una alerta convencional.

En el Sistema B, la utilización de un código Honeytoken genera adicionalmente un evento de seguridad independiente.

## Estructura del proyecto

- `app.py`: aplicación web principal.
- `database.py`: gestión de la base de datos.
- `experimentos.py`: ejecución de los escenarios experimentales.
- `analisis.py`: procesamiento de resultados y cálculo de métricas.
- `verificar.py`: verificación y exportación de los registros.
- `templates/`: plantillas HTML.
- `static/`: recursos y estilos de la interfaz.
- `resultados_experimentos.csv`: resultados exportados de las sesiones experimentales.

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone URL_DEL_REPOSITORIO
cd honeytoken-promotional-codes
```

Sustituir `URL_DEL_REPOSITORIO` por la dirección HTTPS del repositorio de GitHub.

### 2. Crear un entorno virtual

```bash
python -m venv .venv
```

### 3. Activar el entorno virtual

En Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 5. Ejecutar la aplicación

```bash
python app.py
```

Abrir en el navegador:

`http://127.0.0.1:5000`

## Ejecución de los experimentos

Con la aplicación detenida, ejecutar:

```bash
python experimentos.py
```

Para calcular las métricas:

```bash
python analisis.py
```

Para verificar y exportar los registros:

```bash
python verificar.py
```

## Resultados experimentales

Se analizaron 80 sesiones experimentales: 40 correspondientes al Sistema A y 40 al Sistema B.

La evaluación de la detección convencional obtuvo los mismos resultados para ambos sistemas:

- Recall: 50 %
- Falsos positivos (FPR): 0 %
- Precisión: 100 %
- Exactitud: 75 %

Adicionalmente, se evaluó durante el procesamiento posterior una política combinada para el Sistema B, que considera tanto las alertas convencionales como los eventos Honeytoken:

- Recall: 50 %
- Falsos positivos (FPR): 25 %
- Precisión: 66.67 %
- Exactitud: 62.5 %

Estos resultados corresponden a los escenarios controlados definidos para este experimento y no representan una evaluación de producción.

## Alcance y limitaciones

El proyecto se limita a una aplicación web simulada y a escenarios controlados de enumeración automatizada de códigos promocionales.

Los resultados permiten observar el comportamiento de las dos configuraciones bajo las condiciones establecidas, pero no deben generalizarse a sistemas comerciales o entornos de producción.

## Autoría

Proyecto académico desarrollado como parte de la investigación en Ingeniería Electrónica y Telecomunicaciones.