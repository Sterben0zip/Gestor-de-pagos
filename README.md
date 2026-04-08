# Gestor de Pagos (Tkinter)

Aplicacion de escritorio en Python para:

- Registrar deudores.
- Personalizar el titulo de la seccion de deudores (por defecto: `Deudores`).
- Registrar productos con precio.
- Asignar productos (cargos) por deudor.
- Ver total por deudor y total general.

## Estructura del proyecto

- `app.py`: punto de entrada.
- `backend/models`: entidades de datos (`Debtor`, `Product`, `Charge`, `AppData`).
- `backend/repositories`: persistencia JSON.
- `backend/services`: logica de negocio.
- `frontend/panels`: UI dividida por secciones.
- `frontend/app.py`: ventana principal y orquestacion entre frontend y backend.

## Requisitos

- Python 3.10+ (incluye Tkinter en la instalacion estandar).

## Ejecutar

```bash
python app.py
```

## Generar EXE (Windows)

```powershell
powershell -ExecutionPolicy Bypass -File .\build_exe.ps1
```

El ejecutable queda en:

- `dist/GestorDePagos.exe`

La base de datos queda separada del ejecutable en:

- `dist/data/pagos_data.json`

## Compatibilidad con bases anteriores

Si `data/pagos_data.json` no existe, la app intenta migrar automaticamente desde archivos de versiones anteriores, por ejemplo:

- `pagos_data.json` (formato JSON anterior en la carpeta del exe/proyecto)
- `database.db` (SQLite legado)
- `data/database.db`

## Uso rapido

1. En la seccion izquierda, agrega deudores.
2. En la seccion central, agrega productos y su precio.
3. Selecciona un deudor y agrega cargos (producto + cantidad).
4. En la seccion derecha veras el total del deudor seleccionado y el total por cada deudor.

## Persistencia

Los datos se guardan automaticamente en `data/pagos_data.json`.
