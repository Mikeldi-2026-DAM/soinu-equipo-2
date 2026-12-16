import io
import csv
import re
import uuid
import sqlite3
from datetime import datetime
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

app = FastAPI(title="SOINU Web & API")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

DB_PATH = "soinu.db"
LETRAS = "TRWAGMYFPDXBNJZSQVHLCKE"
ADMIN_PASS = "SOINU2026"

CUPONES_DESCUENTO = {
    "SOINU10": 0.10,
    "BILBAO2026": 0.15,
    "ESTUDIANTE20": 0.20,
}

ENTRADAS_BASE = [
    {
        "id": 1,
        "nombre": "Entrada General (Día Suelto)",
        "zona": "Anillo 2 · Pista General",
        "descripcion": "Acceso general al recinto durante una jornada completa. Incluye acceso a los 4 escenarios principales y zona gastronómica.",
        "precio": 35.0,
        "plazas_totales": 100,
        "plazas_libres": 45,
        "max_por_compra": 6,
        "imagen": "https://images.unsplash.com/photo-1459749411175-04bf5292ceea?auto=format&fit=crop&w=800&q=80"
    },
    {
        "id": 2,
        "nombre": "Abono Completo (3 Días)",
        "zona": "Anillos 1 + 2 · Acceso Total 3 Días",
        "descripcion": "Acceso ilimitado los tres días del festival SOINU con pulsera reacceso incluida y vaso reutilizable oficial.",
        "precio": 85.0,
        "plazas_totales": 50,
        "plazas_libres": 12,
        "max_por_compra": 6,
        "imagen": "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?auto=format&fit=crop&w=800&q=80"
    },
    {
        "id": 3,
        "nombre": "Experiencia VIP",
        "zona": "Anillo 1 · Front Stage + Backstage",
        "descripcion": "Acceso preferente sin colas, plataforma elevada con visibilidad directa, barra privada, baños exclusivos y pack de bienvenida.",
        "precio": 150.0,
        "plazas_totales": 20,
        "plazas_libres": 0,
        "max_por_compra": 4,
        "imagen": "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?auto=format&fit=crop&w=800&q=80"
    },
    {
        "id": 4,
        "nombre": "Entrada Movilidad Reducida (PMR)",
        "zona": "Anillo 3 · Plataforma Accesible + Acompañante",
        "descripcion": "Acceso adaptado sin barreras arquitectónicas, visibilidad garantizada en plataforma PMR y entrada gratuita para 1 acompañante.",
        "precio": 35.0,
        "plazas_totales": 15,
        "plazas_libres": 8,
        "max_por_compra": 2,
        "imagen": "https://images.unsplash.com/photo-1501281668745-f7f57925c3b4?auto=format&fit=crop&w=800&q=80"
    }
]

EXTRAS_BASE = [
    {
        "id": 101,
        "categoria": "Bebidas & Barra",
        "nombre": "Pack 5 Consumiciones + Vaso Oficial",
        "descripcion": "5 tokens canjeables por cerveza, kalimotxo, refrescos o combinados en cualquier barra del recinto + vaso reutilizable SOINU 2026.",
        "precio": 22.0,
        "stock_total": 200,
        "stock_libre": 134,
        "max_por_compra": 10,
        "imagen": "https://images.unsplash.com/photo-1514362545857-3bc16c4c7d1b?auto=format&fit=crop&w=800&q=80"
    },
    {
        "id": 102,
        "categoria": "Bebidas & Barra",
        "nombre": "Cubo 6 Consumiciones Frías + Hielo",
        "descripcion": "Cubo térmico con 6 bebidas frías listo para recoger en barra rápida sin esperar colas entre conciertos.",
        "precio": 24.0,
        "stock_total": 120,
        "stock_libre": 58,
        "max_por_compra": 5,
        "imagen": "https://images.unsplash.com/photo-1535958636474-b021ee887b13?auto=format&fit=crop&w=800&q=80"
    },
    {
        "id": 103,
        "categoria": "Bebidas & Barra",
        "nombre": "Bono Hidratación (Refrescos y Agua 1 Día)",
        "descripcion": "Pulsera válida para 6 refrescos o botellas de agua mineral durante una jornada completa.",
        "precio": 12.0,
        "stock_total": 150,
        "stock_libre": 92,
        "max_por_compra": 6,
        "imagen": "https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?auto=format&fit=crop&w=800&q=80"
    },
    {
        "id": 104,
        "categoria": "Merch Oficial",
        "nombre": "Camiseta Oficial SOINU 2026 (Algodón Orgánico)",
        "descripcion": "Edición limitada Bilbao con el cartel completo de artistas estampado en la espalda. Recogida en el stand oficial.",
        "precio": 25.0,
        "stock_total": 80,
        "stock_libre": 27,
        "max_por_compra": 5,
        "imagen": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=800&q=80"
    },
    {
        "id": 105,
        "categoria": "Merch Oficial",
        "nombre": "Sudadera Oversize SOINU Night Edition",
        "descripcion": "Sudadera de alto gramaje con capucha y bordado frontal. Ideal para cuando refresca por la noche en Bilbao.",
        "precio": 48.0,
        "stock_total": 50,
        "stock_libre": 14,
        "max_por_compra": 4,
        "imagen": "https://images.unsplash.com/photo-1556821840-3a63f95609a7?auto=format&fit=crop&w=800&q=80"
    },
    {
        "id": 106,
        "categoria": "Servicios",
        "nombre": "Consigna / Locker con Cargador USB (3 Días)",
        "descripcion": "Taquilla privada vigilada 24h con toma USB-C y enchufe para guardar mochila, chaqueta y cargar el móvil.",
        "precio": 18.0,
        "stock_total": 60,
        "stock_libre": 19,
        "max_por_compra": 3,
        "imagen": "https://media.istockphoto.com/id/852162630/photo/close-up-of-storage-lockers-and-locker-numbers.jpg?s=170667a&w=0&k=20&c=PKhr-0pTlaVjZ8NyxWp11RmSHCwSj1qSyoB5mvgeHj8="
    }
]

CARTEL_FESTIVAL = [
    {
        "dia_id": "jueves",
        "fecha": "Jueves · 18 Julio 2026",
        "titulo": "Jornada Inaugural · Sonido Euskadi",
        "conciertos": [
            {"id": "jue-1", "hora": "19:30", "artista": "Nøgen", "escenario": "Escenario Ría", "estilo": "Folk Pop"},
            {"id": "jue-2", "hora": "21:15", "artista": "Bulego", "escenario": "Escenario Principal Bilbao", "estilo": "Synth Pop"},
            {"id": "jue-3", "hora": "23:15", "artista": "ZETAK", "escenario": "Escenario Principal Bilbao", "estilo": "Electrónica / Pop"},
            {"id": "jue-4", "hora": "01:30", "artista": "Merina Gris", "escenario": "Carpa Txalaparta Club", "estilo": "Electro-Punk"}
        ]
    },
    {
        "dia_id": "viernes",
        "fecha": "Viernes · 19 Julio 2026",
        "titulo": "Noche Indie & Alternativa",
        "conciertos": [
            {"id": "vie-1", "hora": "19:00", "artista": "Ezezez", "escenario": "Escenario Ría", "estilo": "Post-Punk"},
            {"id": "vie-2", "hora": "21:00", "artista": "IZARO", "escenario": "Escenario Principal Bilbao", "estilo": "Pop de Autor"},
            {"id": "vie-3", "hora": "23:30", "artista": "BELAKO", "escenario": "Escenario Principal Bilbao", "estilo": "Indie Rock"},
            {"id": "vie-4", "hora": "01:45", "artista": "Delaporte", "escenario": "Carpa Txalaparta Club", "estilo": "Electrónica Live"}
        ]
    },
    {
        "dia_id": "sabado",
        "fecha": "Sábado · 20 Julio 2026",
        "titulo": "Gran Clausura · Fiesta Total",
        "conciertos": [
            {"id": "sab-1", "hora": "19:30", "artista": "Süne", "escenario": "Escenario Ría", "estilo": "Triki-Pop"},
            {"id": "sab-2", "hora": "21:30", "artista": "CHILL MAFIA", "escenario": "Escenario Principal Bilbao", "estilo": "Urbano / Experimental"},
            {"id": "sab-3", "hora": "23:45", "artista": "CRYSTAL FIGHTERS", "escenario": "Escenario Principal Bilbao", "estilo": "Indie Dance / Folk"},
            {"id": "sab-4", "hora": "02:00", "artista": "Bizzarrap & DJs Invitados", "escenario": "Carpa Txalaparta Club", "estilo": "Closing Set"}
        ]
    }
]

def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def inicializar_bd():
    with conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                apellidos TEXT NOT NULL,
                correo TEXT NOT NULL UNIQUE,
                documento TEXT NOT NULL UNIQUE,
                fecha_alta TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS stock_catalogo (
                item_id INTEGER PRIMARY KEY,
                disponible INTEGER NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS compras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT NOT NULL UNIQUE,
                tipo_articulo TEXT NOT NULL,
                entrada_id INTEGER NOT NULL,
                tipo_nombre TEXT NOT NULL,
                cantidad INTEGER NOT NULL,
                total REAL NOT NULL,
                fecha TEXT NOT NULL,
                nombre_comprador TEXT NOT NULL,
                correo TEXT NOT NULL,
                validada INTEGER NOT NULL DEFAULT 0
            )
        """)
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(compras)").fetchall()]
        if "validada" not in cols:
            conn.execute("ALTER TABLE compras ADD COLUMN validada INTEGER NOT NULL DEFAULT 0")

        for e in ENTRADAS_BASE:
            conn.execute(
                "INSERT OR IGNORE INTO stock_catalogo (item_id, disponible) VALUES (?, ?)",
                (e["id"], e["plazas_libres"])
            )
        for ex in EXTRAS_BASE:
            conn.execute(
                "INSERT OR IGNORE INTO stock_catalogo (item_id, disponible) VALUES (?, ?)",
                (ex["id"], ex["stock_libre"])
            )

inicializar_bd()

class CompraNueva(BaseModel):
    entrada_id: int
    cantidad: int = Field(..., ge=1, le=6)
    nombre_comprador: str = Field(..., min_length=2)
    correo: str = Field(..., pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def generar_localizador() -> str:
    return "SOINU-" + uuid.uuid4().hex[:6].upper()

def obtener_entradas():
    with conectar() as conn:
        filas = {r["item_id"]: r["disponible"] for r in conn.execute("SELECT * FROM stock_catalogo").fetchall()}
    resultado = []
    for e in ENTRADAS_BASE:
        copia = dict(e)
        copia["plazas_libres"] = filas.get(e["id"], e["plazas_libres"])
        resultado.append(copia)
    return resultado

def obtener_extras():
    with conectar() as conn:
        filas = {r["item_id"]: r["disponible"] for r in conn.execute("SELECT * FROM stock_catalogo").fetchall()}
    resultado = []
    for ex in EXTRAS_BASE:
        copia = dict(ex)
        copia["stock_libre"] = filas.get(ex["id"], ex["stock_libre"])
        resultado.append(copia)
    return resultado

def buscar_entrada(entrada_id: int):
    for e in obtener_entradas():
        if e["id"] == entrada_id:
            return e
    return None

def buscar_extra(extra_id: int):
    for item in obtener_extras():
        if item["id"] == extra_id:
            return item
    return None

def buscar_compra(compra_id: int):
    with conectar() as conn:
        fila = conn.execute("SELECT * FROM compras WHERE id = ?", (compra_id,)).fetchone()
    return dict(fila) if fila else None

def calcular_total(precio: float, cantidad: int) -> float:
    return round(precio * cantidad, 2)

def correo_valido(correo: str) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", correo.strip()))

def documento_valido(documento: str) -> bool:
    doc = documento.strip().upper()
    if re.fullmatch(r"\d{8}[A-Z]", doc):
        numero = int(doc[:8])
    elif re.fullmatch(r"[XYZ]\d{7}[A-Z]", doc):
        numero = int(str("XYZ".index(doc[0])) + doc[1:8])
    else:
        return False
    return doc[8] == LETRAS[numero % 23]

def obtener_sesion(request: Request):
    sesion_cookie = request.cookies.get("soinu_sesion")
    if not sesion_cookie:
        return None
    if sesion_cookie == "invitado":
        return {"modo": "invitado", "nombre": "Invitado", "correo": ""}
    if sesion_cookie.startswith("user:"):
        try:
            uid = int(sesion_cookie.split(":")[1])
            with conectar() as conn:
                u = conn.execute("SELECT * FROM usuarios WHERE id = ?", (uid,)).fetchone()
            if u:
                return {
                    "modo": "usuario",
                    "id": u["id"],
                    "nombre": f"{u['nombre']} {u['apellidos']}",
                    "correo": u["correo"]
                }
        except ValueError:
            pass
    return None

def es_admin(request: Request) -> bool:
    return request.cookies.get("soinu_admin") == "1"

def puede_gestionar_usuario(request: Request, sesion, usuario_id: int) -> bool:
    if es_admin(request):
        return True
    return bool(sesion and sesion.get("modo") == "usuario" and sesion.get("id") == usuario_id)

def obtener_estadisticas_admin():
    entradas = obtener_entradas()
    plazas_totales = sum(e["plazas_totales"] for e in entradas)
    plazas_ocupadas = sum(e["plazas_totales"] - e["plazas_libres"] for e in entradas)
    porcentaje_ocupacion = round((plazas_ocupadas / plazas_totales) * 100, 1) if plazas_totales else 0.0

    desglose_entradas = []
    for e in entradas:
        vendidas = e["plazas_totales"] - e["plazas_libres"]
        pct = round((vendidas / e["plazas_totales"]) * 100, 1) if e["plazas_totales"] else 0.0
        desglose_entradas.append({
            "nombre": e["nombre"],
            "zona": e["zona"],
            "vendidas": vendidas,
            "totales": e["plazas_totales"],
            "porcentaje": pct,
        })

    with conectar() as conn:
        resumen = conn.execute(
            "SELECT COUNT(*) AS pedidos, COALESCE(SUM(total), 0) AS recaudacion FROM compras"
        ).fetchone()
        entradas_vendidas = conn.execute(
            "SELECT COALESCE(SUM(cantidad), 0) AS total FROM compras WHERE tipo_articulo = 'entrada'"
        ).fetchone()["total"]

    return {
        "recaudacion_total": round(float(resumen["recaudacion"]), 2),
        "total_pedidos": int(resumen["pedidos"]),
        "entradas_vendidas": int(entradas_vendidas),
        "ocupacion_pct": porcentaje_ocupacion,
        "plazas_ocupadas": plazas_ocupadas,
        "plazas_totales": plazas_totales,
        "desglose_entradas": desglose_entradas,
    }

# --- API JSON ---
@app.get("/api/entradas")
def api_listar_entradas():
    return obtener_entradas()

@app.get("/api/entradas/{entrada_id}")
def api_detalle_entrada(entrada_id: int):
    entrada = buscar_entrada(entrada_id)
    if not entrada:
        raise HTTPException(status_code=404, detail="Tipo de entrada no encontrado")
    return entrada

@app.get("/api/extras")
def api_listar_extras():
    return obtener_extras()

@app.post("/api/compras", status_code=201)
def api_crear_compra(datos: CompraNueva):
    entrada = buscar_entrada(datos.entrada_id)
    if not entrada:
        raise HTTPException(status_code=404, detail="El tipo de entrada no existe")
    if datos.cantidad > entrada["max_por_compra"]:
        raise HTTPException(status_code=422, detail=f"Máximo {entrada['max_por_compra']} entradas por compra")
    if entrada["plazas_libres"] < datos.cantidad:
        raise HTTPException(status_code=409, detail="No quedan suficientes plazas libres")

    codigo = generar_localizador()
    total = calcular_total(entrada["precio"], datos.cantidad)
    fecha = datetime.now().isoformat(timespec="seconds")

    with conectar() as conn:
        conn.execute(
            "UPDATE stock_catalogo SET disponible = disponible - ? WHERE item_id = ?",
            (datos.cantidad, entrada["id"])
        )
        cur = conn.execute(
            """INSERT INTO compras (codigo, tipo_articulo, entrada_id, tipo_nombre, cantidad, total, fecha, nombre_comprador, correo)
               VALUES (?, 'entrada', ?, ?, ?, ?, ?, ?, ?)""",
            (codigo, entrada["id"], entrada["nombre"], datos.cantidad, total, fecha, datos.nombre_comprador.strip(), datos.correo.strip().lower())
        )
        compra_id = cur.lastrowid

    return buscar_compra(compra_id)

@app.get("/api/compras/{compra_id}")
def api_detalle_compra(compra_id: int):
    compra = buscar_compra(compra_id)
    if not compra:
        raise HTTPException(status_code=404, detail="Compra no encontrada")
    return compra

# --- PANTALLA DE ACCESO (LOGIN / REGISTRO / INVITADO) ---
@app.get("/acceso", response_class=HTMLResponse)
def pantalla_acceso(request: Request, tab: str = "login"):
    sesion = obtener_sesion(request)
    return templates.TemplateResponse(
        request, "acceso.html",
        {"sesion": sesion, "tab": tab, "error_login": None, "error_registro": None, "form_reg": {}}
    )

@app.post("/acceso/login", response_class=HTMLResponse)
def procesar_login(request: Request, correo: str = Form(...), documento: str = Form(...)):
    correo_limpio = correo.strip().lower()
    doc_limpio = documento.strip().upper()
    with conectar() as conn:
        usuario = conn.execute(
            "SELECT * FROM usuarios WHERE correo = ? AND documento = ?",
            (correo_limpio, doc_limpio)
        ).fetchone()

    if not usuario:
        return templates.TemplateResponse(
            request, "acceso.html",
            {
                "sesion": None,
                "tab": "login",
                "error_login": "No existe ninguna cuenta con ese correo y DNI/NIE. Revisa los datos o regístrate.",
                "error_registro": None,
                "form_reg": {}
            },
            status_code=400
        )

    resp = RedirectResponse(url="/", status_code=303)
    resp.set_cookie(key="soinu_sesion", value=f"user:{usuario['id']}", httponly=True)
    return resp

@app.post("/acceso/registro", response_class=HTMLResponse)
def procesar_registro_acceso(
    request: Request,
    nombre: str = Form(...),
    apellidos: str = Form(...),
    correo: str = Form(...),
    documento: str = Form(...)
):
    nombre = nombre.strip()
    apellidos = apellidos.strip()
    correo = correo.strip().lower()
    documento = documento.strip().upper()
    form_reg = {"nombre": nombre, "apellidos": apellidos, "correo": correo, "documento": documento}

    error = None
    if not nombre or not apellidos:
        error = "Nombre y apellidos son obligatorios."
    elif not correo_valido(correo):
        error = "El formato del correo electrónico no es válido."
    elif not documento_valido(documento):
        error = "El DNI o NIE no es válido. Revisa los números y la letra."

    if error:
        return templates.TemplateResponse(
            request, "acceso.html",
            {"sesion": None, "tab": "registro", "error_login": None, "error_registro": error, "form_reg": form_reg},
            status_code=400
        )

    fecha_alta = datetime.now().isoformat(timespec="seconds")
    try:
        with conectar() as conn:
            cur = conn.execute(
                "INSERT INTO usuarios (nombre, apellidos, correo, documento, fecha_alta) VALUES (?, ?, ?, ?, ?)",
                (nombre, apellidos, correo, documento, fecha_alta)
            )
            nuevo_id = cur.lastrowid
    except sqlite3.IntegrityError:
        return templates.TemplateResponse(
            request, "acceso.html",
            {
                "sesion": None,
                "tab": "registro",
                "error_login": None,
                "error_registro": "Ya existe un usuario con ese correo o DNI/NIE. Inicia sesión en la pestaña anterior.",
                "form_reg": form_reg
            },
            status_code=400
        )

    resp = RedirectResponse(url="/", status_code=303)
    resp.set_cookie(key="soinu_sesion", value=f"user:{nuevo_id}", httponly=True)
    return resp

@app.post("/acceso/invitado")
def entrar_invitado():
    resp = RedirectResponse(url="/", status_code=303)
    resp.set_cookie(key="soinu_sesion", value="invitado", httponly=True)
    return resp

@app.post("/acceso/salir")
def cerrar_sesion():
    resp = RedirectResponse(url="/acceso", status_code=303)
    resp.delete_cookie(key="soinu_sesion")
    return resp

# --- PÁGINAS DE ENTRADAS, CARTEL E INFO ---
@app.get("/", response_class=HTMLResponse)
def portada(request: Request):
    sesion = obtener_sesion(request)
    if not sesion:
        return RedirectResponse(url="/acceso", status_code=303)
    return templates.TemplateResponse(request, "index.html", {"entradas": obtener_entradas(), "sesion": sesion})

@app.get("/cartel", response_class=HTMLResponse)
def pagina_cartel(request: Request):
    sesion = obtener_sesion(request)
    return templates.TemplateResponse(request, "cartel.html", {"cartel": CARTEL_FESTIVAL, "sesion": sesion})

@app.get("/info", response_class=HTMLResponse)
def pagina_info(request: Request):
    sesion = obtener_sesion(request)
    return templates.TemplateResponse(request, "info.html", {"sesion": sesion})

@app.get("/entradas/{entrada_id}", response_class=HTMLResponse)
def detalle_entrada(request: Request, entrada_id: int):
    sesion = obtener_sesion(request)
    entrada = buscar_entrada(entrada_id)
    if not entrada:
        return templates.TemplateResponse(
            request, "entrada_detalle.html",
            {"entrada": None, "error": "La entrada solicitada no existe.", "form_data": {}, "sesion": sesion},
            status_code=404
        )
    form_inicial = {}
    if sesion and sesion["modo"] == "usuario":
        form_inicial = {"nombre_comprador": sesion["nombre"], "correo": sesion["correo"]}
    return templates.TemplateResponse(
        request, "entrada_detalle.html",
        {"entrada": entrada, "error": None, "form_data": form_inicial, "sesion": sesion}
    )

@app.post("/entradas/{entrada_id}/comprar", response_class=HTMLResponse)
def procesar_compra(
    request: Request,
    entrada_id: int,
    cantidad: int = Form(...),
    nombre_comprador: str = Form(...),
    correo: str = Form(...),
    cupon: str = Form("")
):
    sesion = obtener_sesion(request)
    entrada = buscar_entrada(entrada_id)
    if not entrada:
        raise HTTPException(status_code=404, detail="Entrada no encontrada")

    cupon_limpio = cupon.strip().upper()
    form_data = {
        "cantidad": cantidad,
        "nombre_comprador": nombre_comprador,
        "correo": correo,
        "cupon": cupon_limpio
    }

    error = None
    if not nombre_comprador.strip():
        error = "El nombre del comprador es obligatorio."
    elif not correo_valido(correo):
        error = "Introduce un correo electrónico válido."
    elif cantidad < 1 or cantidad > entrada["max_por_compra"]:
        error = f"Puedes comprar entre 1 y {entrada['max_por_compra']} entradas de este tipo."
    elif entrada["plazas_libres"] < cantidad:
        error = f"Solo quedan {entrada['plazas_libres']} plazas disponibles."
    elif cupon_limpio and cupon_limpio not in CUPONES_DESCUENTO:
        error = f"El código promocional '{cupon_limpio}' no es válido o ha caducado."

    if error:
        return templates.TemplateResponse(
            request, "entrada_detalle.html",
            {"entrada": entrada, "error": error, "form_data": form_data, "sesion": sesion},
            status_code=400
        )

    codigo = generar_localizador()
    total_base = calcular_total(entrada["precio"], cantidad)
    descuento = CUPONES_DESCUENTO.get(cupon_limpio, 0.0)
    total = round(total_base * (1 - descuento), 2)
    nombre_registro = f"{entrada['nombre']} (Cupón {cupon_limpio} -{int(descuento * 100)}%)" if descuento > 0 else entrada["nombre"]
    fecha = datetime.now().isoformat(timespec="seconds")

    with conectar() as conn:
        conn.execute(
            "UPDATE stock_catalogo SET disponible = disponible - ? WHERE item_id = ?",
            (cantidad, entrada["id"])
        )
        cur = conn.execute(
            """INSERT INTO compras (codigo, tipo_articulo, entrada_id, tipo_nombre, cantidad, total, fecha, nombre_comprador, correo)
               VALUES (?, 'entrada', ?, ?, ?, ?, ?, ?, ?)""",
            (codigo, entrada["id"], nombre_registro, cantidad, total, fecha, nombre_comprador.strip(), correo.strip().lower())
        )
        compra_id = cur.lastrowid

    return RedirectResponse(url=f"/compra/{compra_id}", status_code=303)

# --- PÁGINAS DE BEBIDAS, MERCH Y SERVICIOS ---
@app.get("/extras", response_class=HTMLResponse)
def listar_extras(request: Request):
    sesion = obtener_sesion(request)
    return templates.TemplateResponse(request, "extras.html", {"extras": obtener_extras(), "sesion": sesion})

@app.get("/extras/{extra_id}", response_class=HTMLResponse)
def detalle_extra(request: Request, extra_id: int):
    sesion = obtener_sesion(request)
    extra = buscar_extra(extra_id)
    if not extra:
        return templates.TemplateResponse(
            request, "extra_detalle.html",
            {"extra": None, "error": "El producto solicitado no existe.", "form_data": {}, "sesion": sesion},
            status_code=404
        )
    form_inicial = {}
    if sesion and sesion["modo"] == "usuario":
        form_inicial = {"nombre_comprador": sesion["nombre"], "correo": sesion["correo"]}
    return templates.TemplateResponse(
        request, "extra_detalle.html",
        {"extra": extra, "error": None, "form_data": form_inicial, "sesion": sesion}
    )

@app.post("/extras/{extra_id}/comprar", response_class=HTMLResponse)
def procesar_compra_extra(
    request: Request,
    extra_id: int,
    cantidad: int = Form(...),
    nombre_comprador: str = Form(...),
    correo: str = Form(...),
    detalle_opcion: str = Form("")
):
    sesion = obtener_sesion(request)
    extra = buscar_extra(extra_id)
    if not extra:
        raise HTTPException(status_code=404, detail="Producto no encontrado")

    form_data = {
        "cantidad": cantidad,
        "nombre_comprador": nombre_comprador,
        "correo": correo,
        "detalle_opcion": detalle_opcion
    }

    error = None
    if not nombre_comprador.strip():
        error = "El nombre del titular es obligatorio."
    elif not correo_valido(correo):
        error = "Introduce un correo electrónico válido."
    elif cantidad < 1 or cantidad > extra["max_por_compra"]:
        error = f"Puedes reservar entre 1 y {extra['max_por_compra']} unidades."
    elif extra["stock_libre"] < cantidad:
        error = f"Solo quedan {extra['stock_libre']} unidades disponibles."

    if error:
        return templates.TemplateResponse(
            request, "extra_detalle.html",
            {"extra": extra, "error": error, "form_data": form_data, "sesion": sesion},
            status_code=400
        )

    nombre_final = extra["nombre"]
    if detalle_opcion.strip():
        nombre_final = f"{extra['nombre']} · {detalle_opcion.strip()}"

    codigo = generar_localizador()
    total = calcular_total(extra["precio"], cantidad)
    fecha = datetime.now().isoformat(timespec="seconds")

    with conectar() as conn:
        conn.execute(
            "UPDATE stock_catalogo SET disponible = disponible - ? WHERE item_id = ?",
            (cantidad, extra["id"])
        )
        cur = conn.execute(
            """INSERT INTO compras (codigo, tipo_articulo, entrada_id, tipo_nombre, cantidad, total, fecha, nombre_comprador, correo)
               VALUES (?, 'extra', ?, ?, ?, ?, ?, ?, ?)""",
            (codigo, extra["id"], nombre_final, cantidad, total, fecha, nombre_comprador.strip(), correo.strip().lower())
        )
        compra_id = cur.lastrowid

    return RedirectResponse(url=f"/compra/{compra_id}", status_code=303)

# --- CONFIRMACIÓN E HISTORIAL DE COMPRAS CON FILTRO POR FECHA Y TIPO ---
@app.get("/compra/{compra_id}", response_class=HTMLResponse)
def confirmacion_compra(request: Request, compra_id: int):
    sesion = obtener_sesion(request)
    compra = buscar_compra(compra_id)
    if not compra:
        return templates.TemplateResponse(
            request, "compra_confirmacion.html",
            {"compra": None, "sesion": sesion},
            status_code=404
        )
    return templates.TemplateResponse(request, "compra_confirmacion.html", {"compra": compra, "sesion": sesion})

@app.get("/compras", response_class=HTMLResponse)
def listar_compras(request: Request, q: str = "", fecha: str = "", tipo: str = ""):
    sesion = obtener_sesion(request)
    condiciones = []
    parametros = []

    if q.strip():
        termino = f"%{q.strip().lower()}%"
        condiciones.append("(LOWER(correo) LIKE ? OR LOWER(codigo) LIKE ? OR LOWER(nombre_comprador) LIKE ?)")
        parametros.extend([termino, termino, termino])

    if fecha.strip():
        condiciones.append("fecha LIKE ?")
        parametros.append(f"{fecha.strip()}%")

    if tipo.strip():
        if tipo.strip() in ("entrada", "extra"):
            condiciones.append("tipo_articulo = ?")
            parametros.append(tipo.strip())
        elif tipo.strip().isdigit():
            condiciones.append("entrada_id = ?")
            parametros.append(int(tipo.strip()))

    consulta = "SELECT * FROM compras"
    if condiciones:
        consulta += " WHERE " + " AND ".join(condiciones)
    consulta += " ORDER BY id DESC"

    with conectar() as conn:
        filas = conn.execute(consulta, parametros).fetchall()

    return templates.TemplateResponse(
        request, "compras_lista.html",
        {
            "compras": [dict(f) for f in filas],
            "q": q,
            "fecha": fecha,
            "tipo": tipo,
            "entradas_catalogo": ENTRADAS_BASE,
            "sesion": sesion
        }
    )

@app.post("/compras/{compra_id}/anular")
def anular_compra(compra_id: int):
    compra = buscar_compra(compra_id)
    if not compra:
        raise HTTPException(status_code=404, detail="Compra no encontrada")
    with conectar() as conn:
        conn.execute(
            "UPDATE stock_catalogo SET disponible = disponible + ? WHERE item_id = ?",
            (compra["cantidad"], compra["entrada_id"])
        )
        conn.execute("DELETE FROM compras WHERE id = ?", (compra_id,))
    return RedirectResponse(url="/compras", status_code=303)

# --- CONTROL DE ACCESO EN PUERTA (STAFF SCANNER) ---
@app.get("/puerta", response_class=HTMLResponse)
def pantalla_puerta(request: Request):
    sesion = obtener_sesion(request)
    if not es_admin(request):
        return templates.TemplateResponse(request, "admin_login.html", {"sesion": sesion, "error": None}, status_code=403)
    return templates.TemplateResponse(request, "puerta.html", {"sesion": sesion, "resultado": None, "codigo_buscado": ""})

@app.post("/puerta", response_class=HTMLResponse)
def validar_puerta(request: Request, codigo: str = Form(...)):
    sesion = obtener_sesion(request)
    if not es_admin(request):
        return templates.TemplateResponse(request, "admin_login.html", {"sesion": sesion, "error": None}, status_code=403)

    codigo_limpio = codigo.strip().upper()
    with conectar() as conn:
        compra = conn.execute("SELECT * FROM compras WHERE codigo = ?", (codigo_limpio,)).fetchone()
        if not compra:
            resultado = {"estado": "no_encontrado"}
        elif compra["validada"] == 1:
            resultado = {"estado": "ya_usado", "compra": dict(compra)}
        else:
            conn.execute("UPDATE compras SET validada = 1 WHERE id = ?", (compra["id"],))
            resultado = {"estado": "valido", "compra": dict(compra)}

    return templates.TemplateResponse(
        request, "puerta.html",
        {"sesion": sesion, "resultado": resultado, "codigo_buscado": codigo_limpio}
    )

# --- ACCESO ZONA ADMINISTRACIÓN Y EXPORTACIÓN CSV ---
@app.post("/admin/login", response_class=HTMLResponse)
def admin_login(request: Request, clave: str = Form(...)):
    if clave.strip() == ADMIN_PASS:
        resp = RedirectResponse(url="/usuarios", status_code=303)
        resp.set_cookie(key="soinu_admin", value="1", httponly=True)
        return resp
    sesion = obtener_sesion(request)
    return templates.TemplateResponse(
        request, "admin_login.html",
        {"sesion": sesion, "error": "Contraseña de administrador incorrecta."},
        status_code=401
    )

@app.post("/admin/salir")
def admin_salir():
    resp = RedirectResponse(url="/", status_code=303)
    resp.delete_cookie(key="soinu_admin")
    return resp

def generar_csv_ventas():
    with conectar() as conn:
        filas = conn.execute("SELECT * FROM compras ORDER BY id ASC").fetchall()

    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=",")
    writer.writerow(["localizador", "fecha", "cliente", "email", "producto", "cantidad", "precio_unitario", "total"])
    for c in filas:
        precio_unit = round(c["total"] / c["cantidad"], 2) if c["cantidad"] else 0.0
        fecha_corta = c["fecha"][:10]
        writer.writerow([
            c["codigo"],
            fecha_corta,
            c["nombre_comprador"],
            c["correo"],
            c["tipo_nombre"],
            c["cantidad"],
            f"{precio_unit:.2f}",
            f"{c['total']:.2f}",
        ])

    buffer.seek(0)
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=ventas-web.csv"}
    )

@app.get("/admin/ventas.csv")
def exportar_ventas_csv(request: Request):
    if not es_admin(request):
        raise HTTPException(status_code=403, detail="Acceso exclusivo para administradores")
    return generar_csv_ventas()

@app.get("/admin/exportar-csv")
def exportar_compras_csv_alias(request: Request):
    if not es_admin(request):
        raise HTTPException(status_code=403, detail="Acceso exclusivo para administradores")
    return generar_csv_ventas()

# --- PÁGINAS DE USUARIOS / PERFIL (SQLITE PROTEGIDO) ---
@app.get("/usuarios", response_class=HTMLResponse)
def listar_usuarios(request: Request):
    sesion = obtener_sesion(request)
    if not es_admin(request):
        return templates.TemplateResponse(
            request, "admin_login.html",
            {"sesion": sesion, "error": None},
            status_code=403
        )
    with conectar() as conn:
        usuarios = conn.execute("SELECT * FROM usuarios ORDER BY id DESC").fetchall()
    stats = obtener_estadisticas_admin()
    return templates.TemplateResponse(
        request, "usuarios_lista.html",
        {"usuarios": usuarios, "sesion": sesion, "admin": True, "stats": stats}
    )

@app.get("/usuarios/nuevo", response_class=HTMLResponse)
def form_nuevo_usuario(request: Request):
    sesion = obtener_sesion(request)
    if not es_admin(request):
        return templates.TemplateResponse(request, "admin_login.html", {"sesion": sesion, "error": None}, status_code=403)
    return templates.TemplateResponse(
        request, "usuario_form.html",
        {"usuario": None, "error": None, "accion": "/usuarios/nuevo", "titulo": "Nuevo Usuario", "sesion": sesion}
    )

@app.post("/usuarios/nuevo", response_class=HTMLResponse)
def crear_usuario(
    request: Request,
    nombre: str = Form(...),
    apellidos: str = Form(...),
    correo: str = Form(...),
    documento: str = Form(...)
):
    if not es_admin(request):
        raise HTTPException(status_code=403, detail="Acceso exclusivo para administradores")
    sesion = obtener_sesion(request)
    nombre = nombre.strip()
    apellidos = apellidos.strip()
    correo = correo.strip().lower()
    documento = documento.strip().upper()
    datos_form = {"nombre": nombre, "apellidos": apellidos, "correo": correo, "documento": documento}

    if not nombre or not apellidos:
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "Nombre y apellidos son obligatorios.", "accion": "/usuarios/nuevo", "titulo": "Nuevo Usuario", "sesion": sesion},
            status_code=400
        )
    if not correo_valido(correo):
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "El formato del correo no es válido.", "accion": "/usuarios/nuevo", "titulo": "Nuevo Usuario", "sesion": sesion},
            status_code=400
        )
    if not documento_valido(documento):
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "El DNI o NIE no es válido.", "accion": "/usuarios/nuevo", "titulo": "Nuevo Usuario", "sesion": sesion},
            status_code=400
        )

    fecha_alta = datetime.now().isoformat(timespec="seconds")
    try:
        with conectar() as conn:
            cur = conn.execute(
                "INSERT INTO usuarios (nombre, apellidos, correo, documento, fecha_alta) VALUES (?, ?, ?, ?, ?)",
                (nombre, apellidos, correo, documento, fecha_alta)
            )
            nuevo_id = cur.lastrowid
    except sqlite3.IntegrityError:
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "Ya existe un usuario registrado con ese correo o DNI/NIE.", "accion": "/usuarios/nuevo", "titulo": "Nuevo Usuario", "sesion": sesion},
            status_code=400
        )

    return RedirectResponse(url=f"/usuarios/{nuevo_id}", status_code=303)

@app.get("/usuarios/{usuario_id}", response_class=HTMLResponse)
def ficha_usuario(request: Request, usuario_id: int):
    sesion = obtener_sesion(request)
    if not puede_gestionar_usuario(request, sesion, usuario_id):
        raise HTTPException(status_code=403, detail="No tienes permiso para ver el perfil de otro usuario")
    with conectar() as conn:
        usuario = conn.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return templates.TemplateResponse(
        request, "usuario_ficha.html",
        {"usuario": usuario, "sesion": sesion, "es_admin": es_admin(request)}
    )

@app.get("/usuarios/{usuario_id}/editar", response_class=HTMLResponse)
def form_editar_usuario(request: Request, usuario_id: int):
    sesion = obtener_sesion(request)
    if not puede_gestionar_usuario(request, sesion, usuario_id):
        raise HTTPException(status_code=403, detail="No tienes permiso para editar este perfil")
    with conectar() as conn:
        usuario = conn.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return templates.TemplateResponse(
        request, "usuario_form.html",
        {"usuario": dict(usuario), "error": None, "accion": f"/usuarios/{usuario_id}/editar", "titulo": "Editar Datos", "sesion": sesion}
    )

@app.post("/usuarios/{usuario_id}/editar", response_class=HTMLResponse)
def actualizar_usuario(
    request: Request,
    usuario_id: int,
    nombre: str = Form(...),
    apellidos: str = Form(...),
    correo: str = Form(...),
    documento: str = Form(...)
):
    sesion = obtener_sesion(request)
    if not puede_gestionar_usuario(request, sesion, usuario_id):
        raise HTTPException(status_code=403, detail="No tienes permiso para modificar este perfil")
    nombre = nombre.strip()
    apellidos = apellidos.strip()
    correo = correo.strip().lower()
    documento = documento.strip().upper()
    datos_form = {"id": usuario_id, "nombre": nombre, "apellidos": apellidos, "correo": correo, "documento": documento}
    accion = f"/usuarios/{usuario_id}/editar"

    if not nombre or not apellidos:
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "Nombre y apellidos son obligatorios.", "accion": accion, "titulo": "Editar Datos", "sesion": sesion},
            status_code=400
        )
    if not correo_valido(correo):
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "El formato del correo no es válido.", "accion": accion, "titulo": "Editar Datos", "sesion": sesion},
            status_code=400
        )
    if not documento_valido(documento):
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "El DNI o NIE no es válido.", "accion": accion, "titulo": "Editar Datos", "sesion": sesion},
            status_code=400
        )

    try:
        with conectar() as conn:
            cur = conn.execute(
                "UPDATE usuarios SET nombre = ?, apellidos = ?, correo = ?, documento = ? WHERE id = ?",
                (nombre, apellidos, correo, documento, usuario_id)
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="Usuario no encontrado")
    except sqlite3.IntegrityError:
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "Ese correo o DNI/NIE ya pertenece a otro usuario.", "accion": accion, "titulo": "Editar Datos", "sesion": sesion},
            status_code=400
        )

    return RedirectResponse(url=f"/usuarios/{usuario_id}", status_code=303)

@app.post("/usuarios/{usuario_id}/borrar")
def borrar_usuario(request: Request, usuario_id: int):
    sesion = obtener_sesion(request)
    if not puede_gestionar_usuario(request, sesion, usuario_id):
        raise HTTPException(status_code=403, detail="No tienes permiso para eliminar este perfil")
    with conectar() as conn:
        cur = conn.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")

    if sesion and sesion.get("modo") == "usuario" and sesion.get("id") == usuario_id:
        resp = RedirectResponse(url="/acceso", status_code=303)
        resp.delete_cookie(key="soinu_sesion")
        return resp

    return RedirectResponse(url="/usuarios", status_code=303)