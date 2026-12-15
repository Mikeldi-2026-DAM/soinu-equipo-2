# soinu-equipo-2 · Venta de entradas de SOINU

Web con FastAPI y Jinja2 para vender las entradas del festival SOINU. Parte del muro de mensajes de la semana 1
(2.º DAM): los mensajes se han cambiado por tipos de entrada y compras.

## Cómo se arranca

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Abre <http://127.0.0.1:8000/> y, para probar la API, <http://127.0.0.1:8000/docs>.

## Entradas

### Tipos de entrada que se venden

| id | Nombre | Precio | Plazas | Máx. por compra | Qué incluye |
|----|--------|--------|--------|-----------------|-------------|
| 1 | General (1 día) | 25 € | 300 | 6 | Acceso a la pista un día a elegir. |
| 2 | Adaptada | 20 € | 20 | 2 | Zona accesible con buena visibilidad y acceso directo; el acompañante entra gratis. |
| 3 | Abono 3 días | 60 € | 150 | 4 | Acceso a la pista los tres días del festival. |
| 4 | VIP | 90 € | 30 | 2 | Zona VIP con barra propia, aseos y una consumición incluida. Un día. |

### Datos de cada tipo

- `id` (entero): para buscarlo en las rutas `/entradas/{id}`.
- `nombre`: lo que se ve en la tarjeta.
- `descripcion_corta`: una línea para la portada.
- `descripcion`: el texto completo de la página del tipo.
- `precio` (euros, entero): no hay precios con céntimos, así el total se calcula sin errores de redondeo.
- `plazas_totales` y `plazas_libres`: las libres bajan con cada compra; las totales no cambian y sirven para ver cuánto se ha vendido.
- `max_por_compra`: para que una sola persona no se lleve todas las entradas.
- `dias` y `zona`: el comprador necesita saber cuándo y dónde puede entrar.

### Datos de cada compra

- `id`, `tipo_id`, `cantidad`, `total` y `fecha` (fecha y hora en que se hizo).
- Del comprador, solo `nombre` y `correo`: el nombre para identificar la compra en la puerta y el correo para
  enviarle las entradas. No pedimos DNI, teléfono ni dirección porque no los necesitamos.

### Reglas

- **Cantidad**: mínimo 1 y máximo el `max_por_compra` del tipo (nunca más de 6).
- **Sin plazas**: si se piden más entradas de las que quedan libres, la compra no se hace (la API responde 409
  y el formulario muestra el error). Los tipos con 0 plazas libres salen como «Agotada» y no se pueden comprar.
- **Nombre**: obligatorio, entre 2 y 60 caracteres.
- **Correo**: obligatorio, con forma `algo@dominio.ext` (sin espacios, una sola @ y un punto después).
- **Total**: lo calcula siempre el servidor (`precio × cantidad`). Nunca se fía de un precio o total que llegue del
  formulario o de la API; si llega, se ignora.
- **Tipo**: tiene que existir; si no, la compra se rechaza.

## Usuarios

Las personas que se registran en la web de SOINU. Se pueden dar de alta, de baja y modificar sus datos. Se guardan en
SQLite, en la tabla `usuarios`.

### Datos de cada usuario

| Dato | Columna | Tipo y reglas | Por qué se pide |
|------|---------|---------------|-----------------|
| Identificador | `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Para las rutas `/usuarios/{id}`. Lo pone SQLite. |
| Nombre | `nombre` | `TEXT NOT NULL`, de 1 a 60 caracteres | Para saber quién es. |
| Apellidos | `apellidos` | `TEXT NOT NULL`, de 1 a 80 caracteres | Las entradas van a nombre de una persona y en la puerta se comprueba. |
| Correo | `correo` | `TEXT NOT NULL UNIQUE`, con forma de correo, hasta 120 caracteres; se guarda en minúsculas | Las entradas se envían al correo. |
| DNI o NIE | `documento` | `TEXT NOT NULL UNIQUE`, DNI (8 cifras y letra) o NIE (X, Y o Z, 7 cifras y letra) con la letra correcta; se guarda en mayúsculas y sin espacios | Identifica a la persona en la puerta y evita que alguien se registre dos veces. |
| Fecha de alta | `fecha_alta` | `TEXT NOT NULL`, la pone el servidor con `datetime.now().isoformat(timespec="seconds")` | Saber desde cuándo es usuario. |

**Lo que no se pide**, porque de momento no se usa:

- **Teléfono:** todo se avisa por correo.
- **Fecha de nacimiento:** ningún tipo de entrada tiene límite de edad.
- **Contraseña y nombre de usuario:** la web todavía no tiene inicio de sesión.

Si más adelante se necesita alguno de estos datos, se añade.

### Qué no se puede repetir

- **El correo:** dos usuarios no pueden tener el mismo.
- **El DNI o NIE:** dos usuarios no pueden tener el mismo.

Lo comprueba SQLite con `UNIQUE`. Si alguien lo repite, SQLite lanza `sqlite3.IntegrityError`, el servidor lo atrapa y
en el formulario sale un aviso, no un error 500. Como el correo se guarda en minúsculas y el documento en mayúsculas,
`Ane@Correo.com` y `ane@correo.com` cuentan como el mismo correo.

### Qué se puede modificar

| Dato | ¿Se modifica? | Por qué |
|------|---------------|---------|
| `id` | No, nunca | Es la referencia del usuario en las rutas. |
| Nombre y apellidos | Sí | Para corregir erratas o un cambio de apellido. |
| Correo | Sí | Puede cambiar de correo. Sigue sin poder repetirse. |
| DNI o NIE | Sí | Para corregir un documento mal escrito, o si se pasa de NIE a DNI. Se vuelve a validar y sigue sin poder repetirse. |
| `fecha_alta` | No, nunca | Es la fecha en que se dio de alta. |

Al modificar se aplican las mismas comprobaciones que en el alta.

### Qué es una baja

Dar de baja es **borrar la fila** (`DELETE`). Se hace por `POST` con un botón, nunca con un enlace. Si el usuario no
existe, la respuesta es 404.

### Comprobaciones

- **En el servidor (Python):** nombre y apellidos no vacíos, el correo con forma de correo y el DNI o NIE válido.
  Si algo falla, el formulario se vuelve a pintar con el error y con lo que se había escrito (400).
- **En el navegador:** `dni.js` avisa mientras se escribe si el DNI o NIE está mal, y no deja enviar el formulario.
  Esto solo ayuda a quien escribe: quien se salte el JavaScript se encuentra la comprobación del servidor.

## Rutas

| Ruta | Qué hace |
|------|----------|
| `GET /` | Portada: una tarjeta por tipo con precio y plazas libres («Agotada» si no quedan). |
| `GET /entradas/{id}` | Página del tipo con la descripción completa y el botón de comprar. |
| `GET /comprar?tipo={id}` | Formulario de compra. |
| `POST /comprar` | Guarda la compra y redirige con 303 a la confirmación; si algo falla, 400 con el error en la página. |
| `GET /compra/{id}` | Confirmación con el resumen y el total (recargarla no repite la compra). |
| `GET /api/entradas` | Lista de tipos en JSON (200). |
| `GET /api/entradas/{id}` | Un tipo (200 · 404). |
| `POST /api/compras` | Crea una compra (201 · 422 datos mal · 409 sin plazas). |
| `GET /api/compras/{id}` | Una compra (200 · 404). |
| `GET /usuarios` | Lista de usuarios con enlaces a editar y dar de baja (200). |
| `GET /usuarios/nuevo` | Formulario de alta, vacío (200). |
| `POST /usuarios/nuevo` | Comprueba, hace el `INSERT` y redirige a la ficha (303 · 400 con el error en la página). |
| `GET /usuarios/{id}` | Ficha de un usuario (200 · 404). |
| `GET /usuarios/{id}/editar` | Formulario de modificación, relleno con sus datos (200 · 404). |
| `POST /usuarios/{id}/editar` | Comprueba, hace el `UPDATE` y redirige a la ficha (303 · 400 · 404). |
| `POST /usuarios/{id}/borrar` | Baja: `DELETE` y vuelta a la lista (303 · 404). |

Los usuarios se guardan en `soinu.db` (SQLite), que se crea sola al arrancar y no se sube al repo. Las entradas y las
compras siguen en memoria. Para probar documentos en el formulario: en la consola del navegador (F12), `generarDNI()` y
`generarNIE()`.

Para una prueba rápida sin navegador: `python main.py`.

## Créditos

Foto de fondo (`static/fondo.jpg`): [David Recio](https://commons.wikimedia.org/wiki/File:Bilbao_BBK_Live_2024_sanmiguel_ambiente_@davidrecio.jpg), [CC0](https://creativecommons.org/publicdomain/zero/1.0/deed.es) (dominio público), de Wikimedia Commons (versión de 1920 px de ancho). No obliga a citar al autor, pero el crédito sale en el pie de todas las páginas.
