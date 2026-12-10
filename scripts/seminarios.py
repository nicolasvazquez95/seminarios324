"""Lógica común del sitio de seminarios (la usan nuevo.py y prerender.py).

Sin dependencias externas: solo librería estándar de Python 3.
"""
import datetime as dt
import sys
import json
import re
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):  # consolas de Windows en cp1252
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
PROXIMO = ROOT / "proximo.yml"
GENERADO = ROOT / "_generated"

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]

LUGAR_DEFAULT = "Oficina 324, FAMAF"
HORA_DEFAULT = "14:00 hs"
# Números que existen fuera de la secuencia de posts (están en archivo.qmd)
NUMEROS_ESPECIALES = {6, 13}
# Oradores de los seminarios sin post (los de archivo.qmd: invitados y "prohibidos"); cuentan en el contador.
ORADORES_ESPECIALES = ["María Emilia Echeveste", "Bruno Buffa", "Nicolás Martin"]


# ---------------------------------------------------------------- utilidades
def fecha_larga(d: dt.date) -> str:
    return f"{DIAS[d.weekday()].capitalize()} {d.day} de {MESES[d.month - 1]}"


def slugify(texto: str, palabras: int = 5) -> str:
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    ws = re.findall(r"[A-Za-z0-9]+", t)
    ws = [w for w in ws if len(w) > 2 or w.isdigit()][:palabras]
    return "-".join(w.capitalize() if i == 0 else w for i, w in enumerate(ws)) or "seminario"


def proximo_jueves(desde: dt.date | None = None) -> dt.date:
    d = desde or dt.date.today()
    return d + dt.timedelta(days=(3 - d.weekday()) % 7 or 7)


# ------------------------------------------------------------- proximo.yml
# Formato: una línea "clave: valor" donde el valor es JSON (comillas dobles).
# Es YAML válido, se edita a mano sin problemas y no necesita PyYAML.
def leer_proximo() -> dict:
    d = {}
    if not PROXIMO.exists():
        return d
    for linea in PROXIMO.read_text(encoding="utf-8").splitlines():
        if not linea.strip() or linea.lstrip().startswith("#") or ":" not in linea:
            continue
        k, v = linea.split(":", 1)
        v = v.strip()
        try:
            d[k.strip()] = json.loads(v)
        except json.JSONDecodeError:
            d[k.strip()] = v.strip("'\"")
    return d


def escribir_proximo(d: dict) -> None:
    cab = ("# Próximo seminario. Lo lee la portada. Se edita con `python nuevo.py anunciar`\n"
           "# (o a mano: cada valor entre comillas dobles).\n")
    cuerpo = "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in d.items() if v not in (None, ""))
    PROXIMO.write_text(cab + cuerpo, encoding="utf-8")


# -------------------------------------------------------------------- posts
def _campo(fm: str, nombre: str):
    m = re.search(rf"^{nombre}:\s*(.+?)\s*$", fm, re.M)
    return m.group(1).split("#")[0].strip().strip("\"'").replace('\\"', '"') if m else None


def leer_posts() -> list[dict]:
    out = []
    for p in sorted(POSTS.rglob("*.qmd")):
        if any(part.startswith("_") for part in p.relative_to(POSTS).parts):
            continue
        txt = p.read_text(encoding="utf-8")
        m = re.match(r"---\s*\n(.*?)\n---", txt, re.S)
        if not m:
            continue
        fm = m.group(1)
        numero = _campo(fm, "numero")
        if numero is None:  # posts viejos: "*Seminario #23*" en el cuerpo
            mm = re.search(r"Seminario\s*#(\d+)", txt)
            numero = mm.group(1) if mm else None
        try:
            fecha = dt.date.fromisoformat(_campo(fm, "date") or "")
        except ValueError:
            fecha = None
        out.append({
            "path": p, "title": _campo(fm, "title"), "author": _campo(fm, "author") or "",
            "date": fecha, "numero": int(numero) if numero else None,
            "revisar": (_campo(fm, "revisar") or "").lower() == "true",
        })
    return out


SITIO = "https://nicolasvazquez95.github.io/seminarios324/"


def faltantes(post: dict) -> list[str]:
    """Qué le falta a un post: 'resumen' (reconstruido), 'slides', 'fotos'."""
    txt = re.sub(r"<!--.*?-->", "", post["path"].read_text(encoding="utf-8"), flags=re.S)
    falta = []
    if "por completar" in (post["title"] or "").lower():
        falta.append("título")
    if post["revisar"]:
        falta.append("resumen")
    if not re.search(r"presentaci|slides|docs\.google\.com/presentation", txt, re.I):
        falta.append("slides")
    if "/assets/posts/photos/" not in txt:
        falta.append("fotos")
    return falta


def url_post(post: dict) -> str:
    return SITIO + post["path"].relative_to(ROOT).with_suffix(".html").as_posix()


def siguiente_numero() -> int:
    nums = [p["numero"] for p in leer_posts() if p["numero"]]
    return (max(nums) if nums else 0) + 1


def crear_post(d: dict, fotos: list[str] | None = None) -> Path:
    """d: titulo, fecha (date|iso), orador, resumen, hora, lugar, numero, categorias,
    slides (url, opcional), imagen_portada (ruta web, opcional), revisar (bool)."""
    fecha = d["fecha"] if isinstance(d["fecha"], dt.date) else dt.date.fromisoformat(d["fecha"])
    numero = d.get("numero") or siguiente_numero()
    carpeta = POSTS / str(fecha.year)
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / f"{fecha:%m-%d}-{slugify(d['titulo'])}.qmd"
    cats = ", ".join([str(fecha.year)] + list(d.get("categorias") or []))
    esc = lambda s: s.replace('"', '\\"')
    partes = ["---", f'title: "{esc(d["titulo"])}"', f'author: "{esc(d["orador"])}"',
              f'date: "{fecha.isoformat()}"', f"numero: {numero}", f"categories: [{cats}]"]
    if d.get("revisar"):
        partes.append("revisar: true   # contenido reconstruido, borrar esta línea al revisar")
    partes += ["---", ""]
    if d.get("imagen_portada"):
        partes += [f'![]({d["imagen_portada"]}){{fig-align="center" width="853"}}', ""]
    partes += ["## Resumen", d.get("resumen") or "*Resumen pendiente.*", ""]
    if d.get("slides"):
        partes += [f"[Link a la presentación]({d['slides']})", ""]
    partes += ["## Datos", "", f"**Hora:** {d.get('hora') or HORA_DEFAULT}", "",
               f"**Lugar:** {d.get('lugar') or LUGAR_DEFAULT}", "", f"*Seminario #{numero}*", "",
               "## El evento", ""]
    for f in fotos or []:
        partes += [f'![]({f}){{fig-align="center" width="1280"}}', ""]
    ruta.write_text("\n".join(partes), encoding="utf-8")
    return ruta


def dias_sin_seminario() -> set:
    """Fechas justificadas en sin_seminario.txt (admite rangos AAAA-MM-DD..AAAA-MM-DD)."""
    out = set()
    f = ROOT / "sin_seminario.txt"
    if not f.exists():
        return out
    for linea in f.read_text(encoding="utf-8").splitlines():
        if not linea.strip() or linea.lstrip().startswith("#"):
            continue
        rango = linea.split(":", 1)[0].strip()
        a, _, b = rango.partition("..")
        d0 = dt.date.fromisoformat(a)
        d1 = dt.date.fromisoformat(b) if b else d0
        while d0 <= d1:
            out.add(d0)
            d0 += dt.timedelta(days=1)
    return out


# ------------------------------------------------- includes de la portada
def bloque_proximo(hoy: dt.date | None = None) -> str:
    hoy = hoy or dt.date.today()
    p = leer_proximo()
    vigente = False
    if p.get("estado") == "anunciado" and p.get("fecha"):
        vigente = dt.date.fromisoformat(p["fecha"]) >= hoy
    if vigente:
        f = dt.date.fromisoformat(p["fecha"])
        l = [f"**Título:** {p.get('titulo', 'A confirmar')}", ""]
        l += [f"**Fecha y Hora:** {fecha_larga(f)}" + (f", {p['hora']}" if p.get("hora") else ""), ""]
        if p.get("lugar"):
            l += [f"**Lugar:** {p['lugar']}", ""]
        if p.get("orador"):
            l += [f"**Expositor/a:** {p['orador']}", ""]
        if p.get("resumen"):
            l += [f"**Resumen:** {p['resumen']}", ""]
        return "::: {.callout-important appearance=\"simple\"}\n\n" + "\n".join(l) + "\n:::\n"
    msg = p.get("mensaje") or ("Por ahora no hay ningún seminario anunciado. "
                               "Si te da curiosidad el pasado, pasá por el [Archivo](archivo.qmd).")
    return f"::: {{.callout-note appearance=\"simple\"}}\n\n{msg}\n\n:::\n"


def bloque_contador(hoy: dt.date | None = None) -> str:
    hoy = hoy or dt.date.today()
    posts = leer_posts()
    nums = [p["numero"] for p in posts if p["numero"]]
    total = max(nums) if nums else len(posts)
    oradores = {o.lower() for o in ORADORES_ESPECIALES}
    for p in posts:
        for a in re.split(r",| y ", re.sub(r"\(.*?\)", "", p["author"])):
            if a.strip():
                oradores.add(a.strip().lower())
    fechas = sorted(p["date"] for p in posts if p["date"])
    ultimo = f" El último fue hace {(hoy - fechas[-1]).days} días." if fechas and fechas[-1] <= hoy else ""
    return (f"::: {{.contador}}\n**{total}** seminarios dados · **{len(oradores)}** oradores distintos "
            f"que se animaron a hablar.{ultimo}\n:::\n")


def generar_includes() -> list[str]:
    """Escribe _generated/*.md y devuelve avisos para mostrar al usuario."""
    GENERADO.mkdir(exist_ok=True)
    (GENERADO / "proximo.md").write_text(bloque_proximo(), encoding="utf-8")
    (GENERADO / "contador.md").write_text(bloque_contador(), encoding="utf-8")
    avisos = []
    posts = leer_posts()
    nums = sorted(p["numero"] for p in posts if p["numero"])
    if nums:
        faltan = [n for n in range(nums[0], nums[-1] + 1) if n not in nums and n not in NUMEROS_ESPECIALES]
        if faltan:
            avisos.append(f"Números de seminario sin post: {faltan}")
        dup = sorted({n for n in nums if nums.count(n) > 1})
        if dup:
            avisos.append(f"Números repetidos: {dup}")
    fechas = sorted(p["date"] for p in posts if p["date"] and p["date"].year == dt.date.today().year)
    justif = dias_sin_seminario()
    huecos = []
    for a, b in zip(fechas, fechas[1:]):
        jueves = [a + dt.timedelta(days=k) for k in range(1, (b - a).days) if (a + dt.timedelta(days=k)).weekday() == 3]
        if any(j not in justif for j in jueves):
            huecos.append(f"{a:%d/%m} a {b:%d/%m}")
    if huecos:
        avisos.append(f"Huecos de más de 9 días entre posts (¿faltan seminarios?): {', '.join(huecos)}")
    rev = [p["path"].name for p in posts if p["revisar"]]
    if rev:
        avisos.append(f"{len(rev)} posts con contenido reconstruido por revisar: {', '.join(rev)}")
    p = leer_proximo()
    if p.get("estado") == "anunciado" and p.get("fecha") and dt.date.fromisoformat(p["fecha"]) < dt.date.today():
        avisos.append("proximo.yml está vencido: correr `python nuevo.py archivar` (o `receso`).")
    return avisos
