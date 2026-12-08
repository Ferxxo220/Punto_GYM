# Guía del repositorio

## Estructura del proyecto

La aplicación de FastAPI está en `backend/app/`. Define las tablas con SQLAlchemy en `models.py`, valida las entradas y salidas de la API en `schemas.py` y coloca las reglas de negocio puras en `reglas.py`. Organiza las rutas HTTP en `routers/`, la coordinación de operaciones y transacciones en `servicios/` y el acceso a la base de datos en `crud/`. Usa nombres de módulo como `planes.py`, `socios.py` y `pagos.py`.

Guarda las migraciones de Alembic en `backend/migrations/`, las pruebas en `backend/tests/` y los archivos HTML, CSS, JavaScript y recursos estáticos en `frontend/`.

### Árbol previsto

```text
ServicioSocialPuntoDeVenta2/
├── AGENTS.md
├── .gitignore
├── requirements.txt
├── .venv/
├── backend/
│   ├── .env
│   ├── alembic.ini
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # Crea FastAPI y registra las rutas
│   │   ├── config.py        # Lee la configuración de .env
│   │   ├── database.py      # Configura SQLite y las sesiones
│   │   ├── models.py        # Define las tablas y sus relaciones
│   │   ├── schemas.py       # Valida los datos de entrada y salida
│   │   ├── reglas.py        # Calcula vigencias, alertas y diferencias de caja
│   │   ├── routers/         # Rutas HTTP de cada módulo
│   │   │   ├── __init__.py
│   │   │   ├── planes.py
│   │   │   ├── socios.py
│   │   │   ├── pagos.py
│   │   │   ├── membresias.py
│   │   │   ├── turnos.py
│   │   │   ├── caja.py
│   │   │   └── reportes.py
│   │   ├── servicios/       # Reglas de negocio y transacciones
│   │   │   ├── __init__.py
│   │   │   ├── planes.py
│   │   │   ├── socios.py
│   │   │   ├── pagos.py
│   │   │   ├── membresias.py
│   │   │   ├── turnos.py
│   │   │   ├── caja.py
│   │   │   └── reportes.py
│   │   └── crud/            # Consultas, altas, actualizaciones y bajas en SQLite
│   │       ├── __init__.py
│   │       ├── planes.py
│   │       ├── socios.py
│   │       ├── pagos.py
│   │       ├── membresias.py
│   │       ├── turnos.py
│   │       └── caja.py
│   ├── migrations/         # Cambios a las tablas con Alembic
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   └── tests/
│       ├── conftest.py      # Configuración compartida de las pruebas
│       ├── test_reglas.py
│       ├── test_planes.py
│       ├── test_socios.py
│       ├── test_pagos.py
│       ├── test_membresias.py
│       ├── test_turnos.py
│       ├── test_caja.py
│       └── test_reportes.py
└── frontend/
    ├── index.html           # Menú principal
    ├── pantallas/
    │   ├── planes.html
    │   ├── socios.html
    │   ├── pagos.html
    │   ├── membresias.html
    │   └── turnos-caja.html  # Incluye los reportes básicos
    ├── css/
    │   └── estilos.css
    └── js/
        ├── api.js            # Conexión compartida con FastAPI
        ├── planes.js
        ├── socios.js
        ├── pagos.js
        ├── membresias.js
        └── turnos-caja.js
```

## Desarrollo local

Prepara el entorno en PowerShell desde la raíz del repositorio.

- `py -V:3.13 -m venv .venv` crea el entorno virtual de Python.
- `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` instala las dependencias.

Desde `backend/`, ejecuta estos comandos conforme estén disponibles los archivos de cada paso.

- `..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000` inicia la aplicación. Abre `/docs` para consultar la API.
- `..\.venv\Scripts\python.exe -m alembic upgrade head` aplica las migraciones de SQLite.
- `..\.venv\Scripts\python.exe -m pytest` ejecuta las pruebas.

## Estilo de código y pruebas

Usa cuatro espacios de sangría en Python, `snake_case` para módulos y funciones, y `PascalCase` para clases. Usa dos espacios en HTML, CSS y JavaScript. Asigna una sola responsabilidad a cada archivo. Registra el pago y actualiza la membresía en una sola transacción del servicio.

Nombra los archivos de prueba `test_*.py` y las funciones `test_*`. Prueba `reglas.py` con fechas fijas y sin base de datos. Para las pruebas de API, usa `TestClient` de FastAPI y una base temporal de SQLite. Cubre los errores de validación, las fechas límite de vigencia, las solicitudes de pago repetidas y la reversión de transacciones.

### Pruebas en vivo

Además de las pruebas automatizadas, demuestra en vivo el funcionamiento de cada paso. Para las comprobaciones de consola, ejecuta los comandos en una **ventana visible de PowerShell**. En esa misma ventana, indica qué vas a comprobar y qué resultado esperas antes de ejecutar cada prueba. Muestra la salida real, indica si la prueba pasó o falló y deja la ventana abierta al terminar para que el usuario pueda revisarla.

Para los flujos de la aplicación, muestra la prueba en la pantalla correspondiente o en `/docs` desde un navegador visible.

## Aprobación de cambios, commits y pull requests

Antes de editar, enumera los archivos que se crearán o modificarán y explica cómo verificarás el paso. Espera la aprobación explícita antes de comenzar ese paso.

Usa mensajes de commit breves en imperativo, como `Agrega el CRUD de planes`. En cada pull request, describe el cambio, indica qué comprobaste, enlaza la incidencia relacionada si existe y adjunta capturas si hay cambios visibles en la interfaz.

## Configuración local

Mantén `.env`, `.venv`, las cachés de pruebas y los archivos SQLite fuera de Git. Guarda la base de datos de trabajo en `%LOCALAPPDATA%\ServicioSocialPuntoDeVenta2\`.
