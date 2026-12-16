# SOINU Festival 2026
Plataforma web de venta de entradas, taquilla, control de acceso y gestión de asistentes en Bilbao hecha con FastAPI, Jinja2 y SQLite.

## Cómo arrancarlo
1. `pip install -r requirements.txt`
2. `uvicorn main:app --reload`
3. Abrir `http://127.0.0.1:8000` (Clave Admin: `SOINU2026`)

## Rutas de la web
- Web y compra de entradas: http://127.0.0.1:8000
- Historial y filtros (fecha y tipo): http://127.0.0.1:8000/compras
- Panel de administración: http://127.0.0.1:8000/usuarios (clave SOINU2026)
- Control de acceso en puerta: http://127.0.0.1:8000/puerta
- Descarga CSV de ventas para Odoo: http://127.0.0.1:8000/admin/ventas.csv
- Pruebas de la API (Swagger): http://127.0.0.1:8000/docs

## API para la app móvil

### GET /api/entradas
Devuelve la lista de entradas con sus precios, zonas y las `plazas_libres` que quedan en tiempo real.

Ejemplo de respuesta (200):
```json
[
  {
    "id": 1,
    "nombre": "Entrada General (Día Suelto)",
    "zona": "Anillo 2 · Pista General",
    "precio": 35.0,
    "plazas_totales": 100,
    "plazas_libres": 45,
    "max_por_compra": 6
  }
]