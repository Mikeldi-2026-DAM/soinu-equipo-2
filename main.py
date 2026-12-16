import re
import sqlite3
from datetime import datetime
from threading import Lock

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from db import conectar, crear_tablas

app = FastAPI(title="Entradas SOINU")
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")   # dni.js y lo que venga
crear_tablas()


# ---------- DATOS ----------

ENTRADAS = [
    {
        "id": 1,
        "nombre": "General (1 día)",
        "descripcion_corta": "Acceso a la pista un día a elegir.",
        "descripcion": "Entrada de un día para la pista del festival. Elige el día al entrar; "
                       "con la pulsera puedes salir y volver a entrar ese mismo día.",
        "precio": 25,
        "plazas_totales": 300,
        "plazas_libres": 300,
        "max_por_compra": 6,
        "dias": "Un día a elegir",
        "zona": "Pista",
    },
    {
        "id": 2,
        "nombre": "Adaptada",
        "descripcion_corta": "Zona accesible; el acompañante entra gratis.",
        "descripcion": "Entrada para personas con movilidad reducida o necesidades de accesibilidad. "
                       "Plataforma elevada con buena visibilidad, acceso directo sin escaleras y aseos "
                       "adaptados al lado. Incluye la entrada gratuita de un acompañante.",
        "precio": 20,
        "plazas_totales": 20,
        "plazas_libres": 20,
        "max_por_compra": 2,
        "dias": "Un día a elegir",
        "zona": "Plataforma accesible",
    },
    {
        "id": 3,
        "nombre": "Abono 3 días",
        "descripcion_corta": "Los tres días del festival por menos.",
        "descripcion": "Abono para los tres días del festival con acceso a la pista. "
                       "Sale más barato que comprar tres entradas generales.",
        "precio": 60,
        "plazas_totales": 150,
        "plazas_libres": 150,
        "max_por_compra": 4,
        "dias": "Los tres días",
        "zona": "Pista",
    },
    {
        "id": 4,
        "nombre": "VIP",
        "descripcion_corta": "Zona VIP con barra propia y una consumición.",
        "descripcion": "Acceso a la zona VIP junto al escenario, con barra y aseos propios "
                       "y una consumición incluida. Válida para un día a elegir.",
        "precio": 90,
        "plazas_totales": 30,
        "plazas_libres": 30,
        "max_por_compra": 2,
        "dias": "Un día a elegir",
        "zona": "Zona VIP",
    },
]

COMPRAS = []  # vacía al arrancar

# Para que dos compras a la vez no vendan la misma plaza
CANDADO = Lock()

PATRON_CORREO = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class CompraNueva(BaseModel):
    """Lo que manda el comprador. No hay precio ni total: el total lo calcula el servidor."""
    tipo_id: int
    cantidad: int = Field(ge=1, le=6)
    nombre: str = Field(min_length=2, max_length=60)
    correo: str = Field(max_length=120, pattern=PATRON_CORREO)


def siguiente_id():
    return max((c["id"] for c in COMPRAS), default=0) + 1


def buscar_entrada(entrada_id):
    for e in ENTRADAS:
        if e["id"] == entrada_id:
            return e
    return None


def buscar_compra(compra_id):
    for c in COMPRAS:
        if c["id"] == compra_id:
            return c
    return None


def calcular_total(entrada, cantidad):
    return entrada["precio"] * cantidad


def registrar_compra(tipo_id, cantidad, nombre, correo):
    """Comprueba las reglas, descuenta las plazas y guarda la compra.

    Devuelve (compra, None) si va bien, o (None, (código, mensaje)) si no.
    Nombre y correo ya llegan validados.
    """
    entrada = buscar_entrada(tipo_id)
    if entrada is None:
        return None, (422, "Ese tipo de entrada no existe.")
    if cantidad < 1 or cantidad > entrada["max_por_compra"]:
        return None, (422, f"La cantidad tiene que estar entre 1 y {entrada['max_por_compra']}.")
    with CANDADO:  # comprobar y descontar a la vez, para no vender plazas que ya no hay
        if entrada["plazas_libres"] == 0:
            return None, (409, f"La entrada «{entrada['nombre']}» está agotada.")
        if cantidad > entrada["plazas_libres"]:
            return None, (409, f"Solo quedan {entrada['plazas_libres']} plazas de «{entrada['nombre']}».")
        entrada["plazas_libres"] -= cantidad
        compra = {
            "id": siguiente_id(),
            "tipo_id": entrada["id"],
            "cantidad": cantidad,
            "total": calcular_total(entrada, cantidad),
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "nombre": nombre,
            "correo": correo,
        }
        COMPRAS.append(compra)
    return compra, None


@app.get("/salud")
def salud():
    return {"ok": True, "app": "Entradas SOINU"}


# ---------- API JSON ----------

@app.get("/api/entradas")
def api_entradas():
    return ENTRADAS


@app.get("/api/entradas/{entrada_id}")
def api_entrada(entrada_id: int):
    entrada = buscar_entrada(entrada_id)
    if entrada is None:
        raise HTTPException(status_code=404, detail="No existe ese tipo de entrada")
    return entrada


@app.post("/api/compras", status_code=201)
def api_crear_compra(nueva: CompraNueva):
    compra, error = registrar_compra(nueva.tipo_id, nueva.cantidad, nueva.nombre.strip(), nueva.correo.strip())
    if error:
        codigo, mensaje = error
        raise HTTPException(status_code=codigo, detail=mensaje)
    return compra


@app.get("/api/compras/{compra_id}")
def api_compra(compra_id: int):
    compra = buscar_compra(compra_id)
    if compra is None:
        raise HTTPException(status_code=404, detail="No existe esa compra")
    return compra


# ---------- PÁGINAS ----------

def pagina_error(request, titulo, mensaje, codigo=404):
    return templates.TemplateResponse(
        request, "error.html", {"titulo": titulo, "mensaje": mensaje}, status_code=codigo
    )


def a_entero(texto):
    """'3' -> 3; cualquier otra cosa -> None (para dar una página de error y no un volcado)."""
    return int(texto) if texto.isdigit() else None


# ---------- El festival: fechas, cartel e información (todo inventado) ----------

# Cada día del cartel: los cabezas de cartel salen en grande y el resto por orden de hora.
# "escenario": Monte (el grande, al aire libre) o Carpa (la pequeña, bajo techo).
CARTEL = [
    {
        "dia": "Viernes", "color": "rosa",
        "grupos": [
            {"nombre": "Los Faros del Norte", "estilo": "Indie rock", "hora": "23:30", "escenario": "Monte", "cabeza": True},
            {"nombre": "Marea Eléctrica", "estilo": "Electrónica", "hora": "01:30", "escenario": "Monte", "cabeza": True},
            {"nombre": "La Niebla", "estilo": "Folk", "hora": "18:30", "escenario": "Carpa"},
            {"nombre": "Hondartza Club", "estilo": "Surf rock", "hora": "20:00", "escenario": "Monte"},
            {"nombre": "Ane Lur", "estilo": "Pop", "hora": "21:30", "escenario": "Monte"},
            {"nombre": "Txori Beltza", "estilo": "Post-punk", "hora": "22:30", "escenario": "Carpa"},
            {"nombre": "Neón Atlántico", "estilo": "Synth-pop", "hora": "00:30", "escenario": "Carpa"},
            {"nombre": "Kresal", "estilo": "DJ set", "hora": "02:45", "escenario": "Carpa"},
        ],
    },
    {
        "dia": "Sábado", "color": "naranja",
        "grupos": [
            {"nombre": "Gaueko", "estilo": "Rock", "hora": "23:30", "escenario": "Monte", "cabeza": True},
            {"nombre": "Vértigo Azul", "estilo": "Indie pop", "hora": "21:45", "escenario": "Monte", "cabeza": True},
            {"nombre": "Pólvora Suave", "estilo": "Soul", "hora": "19:00", "escenario": "Carpa"},
            {"nombre": "Las Gaviotas Ruidosas", "estilo": "Garage", "hora": "20:15", "escenario": "Monte"},
            {"nombre": "Ilargi Gorria", "estilo": "Rap", "hora": "22:45", "escenario": "Carpa"},
            {"nombre": "Itsaso Beltz", "estilo": "Darkwave", "hora": "00:15", "escenario": "Carpa"},
            {"nombre": "Cumbre Sonora", "estilo": "Cumbia electrónica", "hora": "01:15", "escenario": "Monte"},
            {"nombre": "Erreka", "estilo": "DJ set", "hora": "02:45", "escenario": "Carpa"},
        ],
    },
    {
        "dia": "Domingo", "color": "cian",
        "grupos": [
            {"nombre": "Sirenas de Hormigón", "estilo": "Rock", "hora": "22:30", "escenario": "Monte", "cabeza": True},
            {"nombre": "Mendi Gaua", "estilo": "Electrónica", "hora": "00:30", "escenario": "Monte", "cabeza": True},
            {"nombre": "Zirimiri", "estilo": "Shoegaze", "hora": "18:00", "escenario": "Carpa"},
            {"nombre": "Brisa Kalima", "estilo": "Pop", "hora": "19:00", "escenario": "Monte"},
            {"nombre": "Polaroid Fantasma", "estilo": "Indie", "hora": "20:30", "escenario": "Monte"},
            {"nombre": "Txistularis del Futuro", "estilo": "Folk electrónico", "hora": "21:30", "escenario": "Carpa"},
            {"nombre": "Bat, Bi, Hiru!", "estilo": "Punk", "hora": "23:30", "escenario": "Carpa"},
            {"nombre": "Azken Argia", "estilo": "DJ set de cierre", "hora": "01:45", "escenario": "Carpa"},
        ],
    },
]


def grupos_del_cartel():
    """Todos los nombres del cartel, primero los cabezas de cartel, para la cinta de la portada."""
    todos = [g for dia in CARTEL for g in dia["grupos"]]
    return [g["nombre"] for g in todos if g.get("cabeza")] + [g["nombre"] for g in todos if not g.get("cabeza")]


@app.get("/", response_class=HTMLResponse)
def portada(request: Request):
    return templates.TemplateResponse(request, "index.html", {"entradas": ENTRADAS, "grupos": grupos_del_cartel()})


@app.get("/cartel", response_class=HTMLResponse)
def pagina_cartel(request: Request):
    return templates.TemplateResponse(request, "cartel.html", {"cartel": CARTEL})


@app.get("/info", response_class=HTMLResponse)
def pagina_info(request: Request):
    return templates.TemplateResponse(request, "info.html", {})


@app.get("/entradas/{entrada_id}", response_class=HTMLResponse)
def pagina_entrada(request: Request, entrada_id: str):
    entrada = buscar_entrada(a_entero(entrada_id))
    if entrada is None:
        return pagina_error(request, "Esa entrada no existe",
                            "El tipo de entrada que buscas no existe o ya no está a la venta.")
    return templates.TemplateResponse(request, "entrada.html", {"entrada": entrada})


# ---------- COMPRAR (POST-redirect-GET) ----------

def formulario_compra(request, datos, error=None, codigo=200):
    return templates.TemplateResponse(
        request, "comprar.html",
        {"entradas": ENTRADAS, "datos": datos, "error": error},
        status_code=codigo,
    )


@app.get("/comprar", response_class=HTMLResponse)
def pagina_comprar(request: Request, tipo: str = ""):
    return formulario_compra(request, {"tipo_id": tipo, "cantidad": 1, "nombre": "", "correo": ""})


@app.post("/comprar", response_class=HTMLResponse)
def comprar(request: Request, tipo_id: str = Form(""), cantidad: str = Form(""),
            nombre: str = Form(""), correo: str = Form("")):
    datos = {"tipo_id": tipo_id.strip(), "cantidad": cantidad.strip(),
             "nombre": nombre.strip(), "correo": correo.strip()}

    # Mismas reglas que CompraNueva, pero el error se pinta en la página
    error = None
    tipo, num = a_entero(datos["tipo_id"]), a_entero(datos["cantidad"])
    if tipo is None:
        error = "Elige un tipo de entrada."
    elif num is None or num < 1:
        error = "La cantidad tiene que ser un número entero de 1 en adelante."
    elif not 2 <= len(datos["nombre"]) <= 60:
        error = "Escribe tu nombre (entre 2 y 60 caracteres)."
    elif len(datos["correo"]) > 120 or not re.fullmatch(PATRON_CORREO, datos["correo"]):
        error = "Ese correo no es válido. Ejemplo: nombre@dominio.com"

    if error is None:
        compra, fallo = registrar_compra(tipo, num, datos["nombre"], datos["correo"])
        if fallo is None:
            return RedirectResponse(f"/compra/{compra['id']}", status_code=303)
        error = fallo[1]

    return formulario_compra(request, datos, error, codigo=400)


@app.get("/compra/{compra_id}", response_class=HTMLResponse)
def confirmacion(request: Request, compra_id: str):
    compra = buscar_compra(a_entero(compra_id))
    if compra is None:
        return pagina_error(request, "Esa compra no existe", "No hay ninguna compra con ese número.")
    entrada = buscar_entrada(compra["tipo_id"])
    return templates.TemplateResponse(request, "confirmacion.html", {"compra": compra, "entrada": entrada})


# ---------- USUARIOS (en SQLite) ----------

LETRAS_DNI = "TRWAGMYFPDXBNJZSQVHLCKE"


def documento_valido(documento):
    """DNI (8 cifras y letra) o NIE (X, Y o Z, 7 cifras y letra): la misma regla que static/dni.js."""
    if re.fullmatch(r"[XYZ]\d{7}[A-Z]", documento):
        numero = int(str("XYZ".index(documento[0])) + documento[1:8])  # la inicial cuenta como 0, 1 o 2
    elif re.fullmatch(r"\d{8}[A-Z]", documento):
        numero = int(documento[:8])
    else:
        return False
    return documento[8] == LETRAS_DNI[numero % 23]


def limpiar_usuario(nombre, apellidos, correo, documento):
    """Como se guarda: sin espacios de más, el correo en minúsculas y el documento en mayúsculas y sin espacios."""
    return {
        "nombre": nombre.strip(),
        "apellidos": apellidos.strip(),
        "correo": correo.strip().lower(),
        "documento": re.sub(r"\s+", "", documento).upper(),
    }


def error_usuario(datos):
    """El primer problema de los datos, o None si están bien."""
    if not 1 <= len(datos["nombre"]) <= 60:
        return "Escribe el nombre (máximo 60 caracteres)."
    if not 1 <= len(datos["apellidos"]) <= 80:
        return "Escribe los apellidos (máximo 80 caracteres)."
    if len(datos["correo"]) > 120 or not re.fullmatch(PATRON_CORREO, datos["correo"]):
        return "Ese correo no es válido. Ejemplo: nombre@dominio.com"
    if not documento_valido(datos["documento"]):
        return "El DNI o NIE no es válido: revisa las cifras y la letra."
    return None


def aviso_repetido(error):
    """Traduce el IntegrityError de UNIQUE a un aviso para el formulario."""
    if "usuarios.correo" in str(error):
        return "Ya hay un usuario con ese correo."
    if "usuarios.documento" in str(error):
        return "Ya hay un usuario con ese DNI o NIE."
    return "Esos datos ya están registrados."


def leer_usuario(usuario_id):
    if usuario_id is None:
        return None
    with conectar() as con:
        fila = con.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,)).fetchone()
    return dict(fila) if fila else None


def no_existe_usuario(request):
    return pagina_error(request, "Ese usuario no existe", "No hay ningún usuario con ese número.")


def formulario_usuario(request, datos, usuario=None, error=None, codigo=200):
    """La misma plantilla para el alta (usuario=None) y para editar (usuario = el que se edita)."""
    return templates.TemplateResponse(
        request, "usuario_form.html", {"datos": datos, "usuario": usuario, "error": error}, status_code=codigo
    )


def fecha(texto):
    """«2026-12-01T09:05:00» → «01/12/2026 09:05»"""
    return datetime.fromisoformat(texto).strftime("%d/%m/%Y %H:%M")


templates.env.filters["fecha"] = fecha


@app.get("/usuarios", response_class=HTMLResponse)
def lista_usuarios(request: Request):
    with conectar() as con:
        usuarios = con.execute("SELECT * FROM usuarios ORDER BY apellidos, nombre").fetchall()
    return templates.TemplateResponse(request, "usuarios.html", {"usuarios": usuarios})


# /usuarios/nuevo va antes que /usuarios/{usuario_id}: si no, «nuevo» se tomaría por un id
@app.get("/usuarios/nuevo", response_class=HTMLResponse)
def nuevo_usuario(request: Request):
    return formulario_usuario(request, limpiar_usuario("", "", "", ""))


@app.post("/usuarios/nuevo", response_class=HTMLResponse)
def alta_usuario(request: Request, nombre: str = Form(""), apellidos: str = Form(""),
                 correo: str = Form(""), documento: str = Form("")):
    datos = limpiar_usuario(nombre, apellidos, correo, documento)
    error = error_usuario(datos)
    if error is None:
        try:
            with conectar() as con:
                cur = con.execute(
                    "INSERT INTO usuarios (nombre, apellidos, correo, documento, fecha_alta) VALUES (?, ?, ?, ?, ?)",
                    (datos["nombre"], datos["apellidos"], datos["correo"], datos["documento"],
                     datetime.now().isoformat(timespec="seconds")),  # la fecha de alta la pone el servidor
                )
            return RedirectResponse(f"/usuarios/{cur.lastrowid}", status_code=303)
        except sqlite3.IntegrityError as e:
            error = aviso_repetido(e)
    return formulario_usuario(request, datos, error=error, codigo=400)


@app.get("/usuarios/{usuario_id}", response_class=HTMLResponse)
def ficha_usuario(request: Request, usuario_id: str):
    usuario = leer_usuario(a_entero(usuario_id))
    if usuario is None:
        return no_existe_usuario(request)
    return templates.TemplateResponse(request, "usuario.html", {"usuario": usuario})


@app.get("/usuarios/{usuario_id}/editar", response_class=HTMLResponse)
def editar_usuario(request: Request, usuario_id: str):
    usuario = leer_usuario(a_entero(usuario_id))
    if usuario is None:
        return no_existe_usuario(request)
    return formulario_usuario(request, usuario, usuario=usuario)


@app.post("/usuarios/{usuario_id}/editar", response_class=HTMLResponse)
def guardar_usuario(request: Request, usuario_id: str, nombre: str = Form(""), apellidos: str = Form(""),
                    correo: str = Form(""), documento: str = Form("")):
    usuario = leer_usuario(a_entero(usuario_id))
    if usuario is None:
        return no_existe_usuario(request)
    datos = limpiar_usuario(nombre, apellidos, correo, documento)
    error = error_usuario(datos)
    if error is None:
        try:
            # El id y la fecha de alta no se tocan nunca
            with conectar() as con:
                cur = con.execute(
                    "UPDATE usuarios SET nombre = ?, apellidos = ?, correo = ?, documento = ? WHERE id = ?",
                    (datos["nombre"], datos["apellidos"], datos["correo"], datos["documento"], usuario["id"]),
                )
            if cur.rowcount == 0:   # lo han borrado mientras se editaba
                return no_existe_usuario(request)
            return RedirectResponse(f"/usuarios/{usuario['id']}", status_code=303)
        except sqlite3.IntegrityError as e:
            error = aviso_repetido(e)
    return formulario_usuario(request, datos, usuario=usuario, error=error, codigo=400)


# La baja va por POST (un formulario con un botón), nunca por un enlace GET
@app.post("/usuarios/{usuario_id}/borrar")
def borrar_usuario(request: Request, usuario_id: str):
    with conectar() as con:
        cur = con.execute("DELETE FROM usuarios WHERE id = ?", (a_entero(usuario_id),))
    if cur.rowcount == 0:
        return no_existe_usuario(request)
    return RedirectResponse("/usuarios", status_code=303)


# ---------- PRUEBA (en tu ordenador: python main.py) ----------
if __name__ == "__main__":
    from aula import Cliente
    c = Cliente(app)
    print(c.get("/salud").json())
    print(c.get("/api/entradas").status_code, "tipos:", len(c.get("/api/entradas").json()))
    print(c.get("/api/entradas/99").status_code, "(esperado 404)")
    r = c.post("/api/compras", json={"tipo_id": 4, "cantidad": 2, "nombre": "Ane", "correo": "ane@ejemplo.com",
                                     "total": 1})  # el total que llega se ignora
    print(r.status_code, r.json())
    print(c.post("/api/compras", json={"tipo_id": 4, "cantidad": 2, "nombre": "Ane", "correo": "sin-arroba"})
          .status_code, "(esperado 422)")
    print(c.get(f"/api/compras/{r.json()['id']}").status_code, "(esperado 200)")
    print(c.get("/").status_code, c.get("/entradas/1").status_code, "(esperado 200 200)")
    print(c.get("/entradas/99").status_code, c.get("/entradas/abc").status_code, "(esperado 404 404)")

    # Formulario (el Cliente sigue la redirección 303 hasta la confirmación)
    r = c.post("/comprar", data={"tipo_id": "1", "cantidad": "3", "nombre": "Iker", "correo": "iker@ejemplo.com"})
    print(r.status_code, r.url, "75 €" in r.text, "(esperado 200 .../compra/2 True)")
    antes = len(COMPRAS)
    c.get(str(r.url))
    print("recargar no repite la compra:", len(COMPRAS) == antes)
    r = c.post("/comprar", data={"tipo_id": "1", "cantidad": "3", "nombre": "Iker", "correo": "mal"})
    print(r.status_code, "Iker" in r.text, "(esperado 400 True: error en la página sin perder lo escrito)")
    r = c.post("/comprar", data={"tipo_id": "4", "cantidad": "2", "nombre": "Mikel", "correo": "m@e.com"})
    while r.status_code == 200:  # comprar VIP hasta agotarla
        r = c.post("/comprar", data={"tipo_id": "4", "cantidad": "2", "nombre": "Mikel", "correo": "m@e.com"})
    print(r.status_code, buscar_entrada(4)["plazas_libres"], "Agotada" in c.get("/").text,
          "(esperado 400 0 True)")
    print(c.post("/api/compras", json={"tipo_id": 4, "cantidad": 1, "nombre": "Ane", "correo": "a@e.com"})
          .status_code, "(esperado 409)")

    # Usuarios: en una base de datos de pruebas, para no tocar soinu.db
    import os
    import db
    db.ARCHIVO = "prueba.db"
    if os.path.exists(db.ARCHIVO):
        os.remove(db.ARCHIVO)
    crear_tablas()
    ane = {"nombre": "Ane", "apellidos": "Etxeberria", "correo": "Ane@Ejemplo.com", "documento": "12345678z"}
    r = c.post("/usuarios/nuevo", data=ane)
    print(r.status_code, r.url, "ane@ejemplo.com" in r.text, "(esperado 200 .../usuarios/1 True: alta y ficha)")
    r = c.post("/usuarios/nuevo", data={**ane, "documento": "X1234567L"})
    print(r.status_code, "Ya hay un usuario con ese correo" in r.text, "(esperado 400 True: correo repetido)")
    r = c.post("/usuarios/nuevo", data={**ane, "correo": "otra@ejemplo.com"})
    print(r.status_code, "Ya hay un usuario con ese DNI" in r.text, "(esperado 400 True: documento repetido)")
    r = c.post("/usuarios/nuevo", data={**ane, "correo": "iker@ejemplo.com", "documento": "12345678A"})
    print(r.status_code, "iker@ejemplo.com" in r.text, "(esperado 400 True: DNI mal sin JavaScript, sin perder lo escrito)")
    r = c.post("/usuarios/1/editar", data={**ane, "apellidos": "Etxeberria Goñi"})
    print(r.status_code, "Etxeberria Goñi" in c.get("/usuarios").text, "(esperado 200 True: modificado)")
    print(c.post("/usuarios/1/borrar").status_code, "Etxeberria" in c.get("/usuarios").text,
          "(esperado 200 False: baja)")
    print(c.get("/usuarios/1").status_code, c.get("/usuarios/1/editar").status_code,
          c.post("/usuarios/1/borrar").status_code, "(esperado 404 404 404)")
