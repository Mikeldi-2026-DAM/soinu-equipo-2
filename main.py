import re
import sqlite3
from datetime import datetime
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

app = FastAPI(title="SOINU Web & API")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

DB_PATH = "soinu.db"
LETRAS = "TRWAGMYFPDXBNJZSQVHLCKE"

def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def crear_tablas():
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

crear_tablas()

ENTRADAS = [
    {
        "id": 1,
        "nombre": "Entrada General (Día Suelto)",
        "descripcion": "Acceso general al recinto durante una jornada completa. Incluye acceso a todos los escenarios principales.",
        "precio": 35.0,
        "plazas_totales": 100,
        "plazas_libres": 45,
        "max_por_compra": 6
    },
    {
        "id": 2,
        "nombre": "Abono Completo (3 Días)",
        "descripcion": "Acceso ilimitado los tres días del festival SOINU con pulsera reacceso incluida.",
        "precio": 85.0,
        "plazas_totales": 50,
        "plazas_libres": 12,
        "max_por_compra": 6
    },
    {
        "id": 3,
        "nombre": "Experiencia VIP",
        "descripcion": "Acceso a plataforma elevada con visibilidad directa, barra privada, baños exclusivos y pack de bienvenida.",
        "precio": 150.0,
        "plazas_totales": 20,
        "plazas_libres": 0,
        "max_por_compra": 4
    }
]

COMPRAS = []

class CompraNueva(BaseModel):
    entrada_id: int
    cantidad: int = Field(..., ge=1, le=6)
    nombre_comprador: str = Field(..., min_length=2)
    correo: str = Field(..., pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def siguiente_id(lista: list) -> int:
    return max((item["id"] for item in lista), default=0) + 1

def buscar_entrada(entrada_id: int):
    for e in ENTRADAS:
        if e["id"] == entrada_id:
            return e
    return None

def buscar_compra(compra_id: int):
    for c in COMPRAS:
        if c["id"] == compra_id:
            return c
    return None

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

# --- API JSON ---
@app.get("/api/entradas")
def api_listar_entradas():
    return ENTRADAS

@app.get("/api/entradas/{entrada_id}")
def api_detalle_entrada(entrada_id: int):
    entrada = buscar_entrada(entrada_id)
    if not entrada:
        raise HTTPException(status_code=404, detail="Tipo de entrada no encontrado")
    return entrada

@app.post("/api/compras", status_code=201)
def api_crear_compra(datos: CompraNueva):
    entrada = buscar_entrada(datos.entrada_id)
    if not entrada:
        raise HTTPException(status_code=404, detail="El tipo de entrada no existe")
    if datos.cantidad > entrada["max_por_compra"]:
        raise HTTPException(status_code=422, detail=f"Máximo {entrada['max_por_compra']} entradas por compra")
    if entrada["plazas_libres"] < datos.cantidad:
        raise HTTPException(status_code=409, detail="No quedan suficientes plazas libres")

    entrada["plazas_libres"] -= datos.cantidad
    nueva_compra = {
        "id": siguiente_id(COMPRAS),
        "entrada_id": entrada["id"],
        "tipo_nombre": entrada["nombre"],
        "cantidad": datos.cantidad,
        "total": calcular_total(entrada["precio"], datos.cantidad),
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "nombre_comprador": datos.nombre_comprador.strip(),
        "correo": datos.correo.strip().lower()
    }
    COMPRAS.append(nueva_compra)
    return nueva_compra

@app.get("/api/compras/{compra_id}")
def api_detalle_compra(compra_id: int):
    compra = buscar_compra(compra_id)
    if not compra:
        raise HTTPException(status_code=404, detail="Compra no encontrada")
    return compra

# --- PÁGINAS DE ENTRADAS Y COMPRAS ---
@app.get("/", response_class=HTMLResponse)
def portada(request: Request):
    return templates.TemplateResponse(request, "index.html", {"entradas": ENTRADAS})

@app.get("/entradas/{entrada_id}", response_class=HTMLResponse)
def detalle_entrada(request: Request, entrada_id: int):
    entrada = buscar_entrada(entrada_id)
    if not entrada:
        return templates.TemplateResponse(
            request, "entrada_detalle.html",
            {"entrada": None, "error": "La entrada solicitada no existe.", "form_data": {}},
            status_code=404
        )
    return templates.TemplateResponse(
        request, "entrada_detalle.html",
        {"entrada": entrada, "error": None, "form_data": {}}
    )

@app.post("/entradas/{entrada_id}/comprar", response_class=HTMLResponse)
def procesar_compra(
    request: Request,
    entrada_id: int,
    cantidad: int = Form(...),
    nombre_comprador: str = Form(...),
    correo: str = Form(...)
):
    entrada = buscar_entrada(entrada_id)
    if not entrada:
        raise HTTPException(status_code=404, detail="Entrada no encontrada")

    form_data = {"cantidad": cantidad, "nombre_comprador": nombre_comprador, "correo": correo}

    error = None
    if not nombre_comprador.strip():
        error = "El nombre del comprador es obligatorio."
    elif not correo_valido(correo):
        error = "Introduce un correo electrónico válido."
    elif cantidad < 1 or cantidad > entrada["max_por_compra"]:
        error = f"Puedes comprar entre 1 y {entrada['max_por_compra']} entradas de este tipo."
    elif entrada["plazas_libres"] < cantidad:
        error = f"Solo quedan {entrada['plazas_libres']} plazas disponibles."

    if error:
        return templates.TemplateResponse(
            request, "entrada_detalle.html",
            {"entrada": entrada, "error": error, "form_data": form_data},
            status_code=400
        )

    entrada["plazas_libres"] -= cantidad
    compra_id = siguiente_id(COMPRAS)
    nueva_compra = {
        "id": compra_id,
        "entrada_id": entrada["id"],
        "tipo_nombre": entrada["nombre"],
        "cantidad": cantidad,
        "total": calcular_total(entrada["precio"], cantidad),
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "nombre_comprador": nombre_comprador.strip(),
        "correo": correo.strip().lower()
    }
    COMPRAS.append(nueva_compra)

    return RedirectResponse(url=f"/compra/{compra_id}", status_code=303)

@app.get("/compra/{compra_id}", response_class=HTMLResponse)
def confirmacion_compra(request: Request, compra_id: int):
    compra = buscar_compra(compra_id)
    if not compra:
        return templates.TemplateResponse(
            request, "compra_confirmacion.html",
            {"compra": None},
            status_code=404
        )
    return templates.TemplateResponse(request, "compra_confirmacion.html", {"compra": compra})

# --- PÁGINAS DE USUARIOS (SQLITE) ---
@app.get("/usuarios", response_class=HTMLResponse)
def listar_usuarios(request: Request):
    with conectar() as conn:
        usuarios = conn.execute("SELECT * FROM usuarios ORDER BY id DESC").fetchall()
    return templates.TemplateResponse(request, "usuarios_lista.html", {"usuarios": usuarios})

@app.get("/usuarios/nuevo", response_class=HTMLResponse)
def form_nuevo_usuario(request: Request):
    return templates.TemplateResponse(
        request, "usuario_form.html",
        {"usuario": None, "error": None, "accion": "/usuarios/nuevo", "titulo": "Nuevo Usuario"}
    )

@app.post("/usuarios/nuevo", response_class=HTMLResponse)
def crear_usuario(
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
    datos_form = {"nombre": nombre, "apellidos": apellidos, "correo": correo, "documento": documento}

    if not nombre or not apellidos:
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "Nombre y apellidos son obligatorios.", "accion": "/usuarios/nuevo", "titulo": "Nuevo Usuario"},
            status_code=400
        )
    if not correo_valido(correo):
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "El formato del correo no es válido.", "accion": "/usuarios/nuevo", "titulo": "Nuevo Usuario"},
            status_code=400
        )
    if not documento_valido(documento):
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "El DNI o NIE no es válido.", "accion": "/usuarios/nuevo", "titulo": "Nuevo Usuario"},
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
            {"usuario": datos_form, "error": "Ya existe un usuario registrado con ese correo o DNI/NIE.", "accion": "/usuarios/nuevo", "titulo": "Nuevo Usuario"},
            status_code=400
        )

    return RedirectResponse(url=f"/usuarios/{nuevo_id}", status_code=303)

@app.get("/usuarios/{usuario_id}", response_class=HTMLResponse)
def ficha_usuario(request: Request, usuario_id: int):
    with conectar() as conn:
        usuario = conn.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return templates.TemplateResponse(request, "usuario_ficha.html", {"usuario": usuario})

@app.get("/usuarios/{usuario_id}/editar", response_class=HTMLResponse)
def form_editar_usuario(request: Request, usuario_id: int):
    with conectar() as conn:
        usuario = conn.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return templates.TemplateResponse(
        request, "usuario_form.html",
        {"usuario": dict(usuario), "error": None, "accion": f"/usuarios/{usuario_id}/editar", "titulo": "Editar Usuario"}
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
    nombre = nombre.strip()
    apellidos = apellidos.strip()
    correo = correo.strip().lower()
    documento = documento.strip().upper()
    datos_form = {"id": usuario_id, "nombre": nombre, "apellidos": apellidos, "correo": correo, "documento": documento}
    accion = f"/usuarios/{usuario_id}/editar"

    if not nombre or not apellidos:
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "Nombre y apellidos son obligatorios.", "accion": accion, "titulo": "Editar Usuario"},
            status_code=400
        )
    if not correo_valido(correo):
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "El formato del correo no es válido.", "accion": accion, "titulo": "Editar Usuario"},
            status_code=400
        )
    if not documento_valido(documento):
        return templates.TemplateResponse(
            request, "usuario_form.html",
            {"usuario": datos_form, "error": "El DNI o NIE no es válido.", "accion": accion, "titulo": "Editar Usuario"},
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
            {"usuario": datos_form, "error": "Ese correo o DNI/NIE ya pertenece a otro usuario.", "accion": accion, "titulo": "Editar Usuario"},
            status_code=400
        )

    return RedirectResponse(url=f"/usuarios/{usuario_id}", status_code=303)

@app.post("/usuarios/{usuario_id}/borrar")
def borrar_usuario(usuario_id: int):
    with conectar() as conn:
        cur = conn.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return RedirectResponse(url="/usuarios", status_code=303)