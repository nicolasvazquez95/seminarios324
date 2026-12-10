#!/usr/bin/env python
"""Gestión de los seminarios de la 324. Uso:

  python nuevo.py anunciar   Anuncia el próximo seminario (portada) y arma el mail para la lista.
  python nuevo.py archivar   Convierte el seminario anunciado en post (con fotos y link a slides).
  python nuevo.py post       Crea un post de un seminario ya dado (invitados, atrasados, etc.).
  python nuevo.py receso     Deja la portada en receso (sin próximo seminario).
  python nuevo.py sinseminario  Anota un jueves sin seminario (feriado, sin quórum...).
  python nuevo.py pedir        Mails a oradores pidiendo slides/fotos/resumen (abre Gmail, no envía).
  python nuevo.py pedirfotos   Mail a un organizador pidiendo las fotos que falten.
  python nuevo.py estado     Muestra qué hay anunciado y avisos pendientes.

Opciones: --no-push (no hace commit/push), --yes (no pide confirmaciones).
"""
import datetime as dt
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
import seminarios as S  # noqa: E402

ROOT = S.ROOT
YES = "--yes" in sys.argv
NO_PUSH = "--no-push" in sys.argv


def preguntar(msg, default=None, obligatorio=False):
    suf = f" [{default}]" if default else ""
    while True:
        r = input(f"{msg}{suf}: ").strip()
        if r:
            return r
        if default is not None:
            return default
        if not obligatorio:
            return ""
        print("  (obligatorio)")


def si(msg, default=True):
    if YES:
        return default
    r = input(f"{msg} [{'S/n' if default else 's/N'}]: ").strip().lower()
    return default if not r else r.startswith(("s", "y"))


def pedir_fecha(default: dt.date) -> dt.date:
    while True:
        r = preguntar("Fecha (AAAA-MM-DD)", default.isoformat())
        try:
            return dt.date.fromisoformat(r)
        except ValueError:
            print("  Formato inválido, ej: 2027-03-11")


def correr(*cmd, check=True):
    print("  $", " ".join(cmd))
    return subprocess.run(cmd, cwd=ROOT, check=check, shell=(sys.platform == "win32"))


def publicar(mensaje: str):
    """Renderiza el sitio y (si se confirma) hace commit + push."""
    print("\nCompilando el sitio con Quarto...")
    correr("quarto", "render")
    if NO_PUSH:
        print("Listo (--no-push: no se hizo commit).")
        return
    correr("git", "status", "--short")
    if not si("¿Hago commit y push a main?"):
        print("Cambios sin commitear. Cuando quieras: git add -A && git commit && git push")
        return
    correr("git", "add", "-A")
    correr("git", "commit", "-m", mensaje)
    correr("git", "push")
    print("Publicado. GitHub Pages tarda 1-2 minutos en actualizar.")


def mail_anuncio(p: dict) -> str:
    f = dt.date.fromisoformat(p["fecha"])
    l = ["Hola a todos!", "",
         f"- El próximo seminario es el *{S.fecha_larga(f)},* a cargo de {p['orador']}."]
    if p.get("titulo"):
        l.append(f"- *Título:* {p['titulo']}")
    if p.get("resumen"):
        l.append(f"- *Resumen:* {p['resumen']}")
    l.append(f"- *Lugar y horario:* {p.get('lugar', S.LUGAR_DEFAULT)}, {p.get('hora', S.HORA_DEFAULT)}")
    l += ["", "*Difundir entre quienes crean merecedores!*", "",
          "Ver resumen completo de la charla, resúmenes de seminarios anteriores, y mucho más "
          "en nuestra página: https://nicolasvazquez95.github.io/seminarios324/", "",
          "Saludos del equipo organizador de los seminarios 324."]
    return "\n".join(l)


def al_portapapeles(texto: str):
    try:
        subprocess.run("clip", input=texto.encode("utf-16le"), check=True, shell=True)
        print("(Copiado al portapapeles.)")
    except Exception:
        pass


# ------------------------------------------------------------------ comandos
def cmd_anunciar():
    p = {"estado": "anunciado"}
    p["titulo"] = preguntar("Título", obligatorio=True)
    p["orador"] = preguntar("Orador/a (ej: Ana Pérez (IFEG))", obligatorio=True)
    p["fecha"] = pedir_fecha(S.proximo_jueves()).isoformat()
    p["hora"] = preguntar("Hora", S.HORA_DEFAULT)
    p["lugar"] = preguntar("Lugar", S.LUGAR_DEFAULT)
    p["resumen"] = preguntar("Resumen (una línea; Enter para dejar vacío)")
    p["numero"] = int(preguntar("Número de seminario", str(S.siguiente_numero())))
    S.escribir_proximo(p)
    mail = mail_anuncio(p)
    print("\n----- Mail para la lista seminarios324@googlegroups.com -----\n" + mail + "\n" + "-" * 30)
    al_portapapeles(mail)
    publicar(f"Anuncio seminario #{p['numero']}: {p['titulo']}")


def _copiar(origen: str, destino_dir: Path, nombre: str) -> str:
    o = Path(origen.strip().strip('"'))
    if not o.exists():
        print(f"  No encuentro {o}, la salteo.")
        return ""
    destino_dir.mkdir(parents=True, exist_ok=True)
    d = destino_dir / (nombre + o.suffix.lower())
    shutil.copy2(o, d)
    return "/" + d.relative_to(ROOT).as_posix()


def _fotos_y_slides(fecha: dt.date):
    fotos = []
    print("Fotos del evento: arrastrá el archivo a esta ventana (o pegá la ruta). Enter vacío para terminar.")
    while True:
        r = input(f"  Foto {len(fotos) + 1}: ").strip()
        if not r:
            break
        nombre = f"{fecha:%Y-%m-%d}" + (f"_{len(fotos) + 1}" if fotos else "")
        ruta = _copiar(r, ROOT / "assets" / "posts" / "photos", nombre)
        if ruta:
            fotos.append(ruta)
    slides = preguntar("Link a las slides, o ruta a un PDF (Enter si no hay)")
    if slides and not slides.startswith("http"):
        slides = _copiar(slides, ROOT / "assets" / "posts" / "slides", S.slugify(f"{fecha:%m-%d}"))
    return fotos, slides


def _armar_post(base: dict):
    d = dict(base)
    d["resumen"] = preguntar("Resumen (pegá el texto en una línea)", d.get("resumen") or "") or d.get("resumen")
    d["categorias"] = [c.strip() for c in preguntar("Categorías separadas por coma (ej: historia, deportes)",
                                                    ", ".join(d.get("categorias", []))).split(",") if c.strip()]
    fotos, slides = _fotos_y_slides(dt.date.fromisoformat(d["fecha"]))
    d["slides"] = slides
    ruta = S.crear_post(d, fotos)
    print(f"Creado {ruta.relative_to(ROOT)}")
    return ruta


def cmd_archivar():
    p = S.leer_proximo()
    if p.get("estado") != "anunciado":
        print("No hay ningún seminario anunciado en proximo.yml. Usá `python nuevo.py post`.")
        return
    print(f"Archivando: {p.get('titulo')} ({p.get('fecha')})")
    _armar_post(p)
    S.escribir_proximo({"estado": "receso"})
    publicar(f"Seminario #{p.get('numero', '')}: {p.get('titulo')}")


def cmd_post():
    d = {"titulo": preguntar("Título", obligatorio=True),
         "orador": preguntar("Orador/a", obligatorio=True),
         "fecha": pedir_fecha(dt.date.today()).isoformat(),
         "hora": preguntar("Hora", S.HORA_DEFAULT), "lugar": preguntar("Lugar", S.LUGAR_DEFAULT),
         "numero": int(preguntar("Número de seminario", str(S.siguiente_numero())))}
    _armar_post(d)
    publicar(f"Seminario #{d['numero']}: {d['titulo']}")


def cmd_receso():
    msg = preguntar("Mensaje para la portada (Enter = mensaje por defecto)")
    S.escribir_proximo({"estado": "receso", "mensaje": msg})
    publicar("Portada: receso")


def cmd_sinseminario():
    f = pedir_fecha(S.proximo_jueves(dt.date.today() - dt.timedelta(days=7)))
    motivo = preguntar("Motivo", "sin quórum")
    with open(ROOT / "sin_seminario.txt", "a", encoding="utf-8") as fh:
        fh.write(f"{f.isoformat()}: {motivo}\n")
    print("Anotado en sin_seminario.txt")


# ------------------------------------------------ pedido de material a oradores
CONTACTOS = ROOT / "contactos.local.txt"   # ignorado por git: son mails personales


def leer_contactos() -> dict:
    c = {}
    if CONTACTOS.exists():
        for l in CONTACTOS.read_text(encoding="utf-8").splitlines():
            if ":" in l and not l.lstrip().startswith("#"):
                n, e = l.split(":", 1)
                c[n.strip()] = e.strip()
    return c


def buscar_contacto(autor: str, contactos: dict) -> tuple[str, str]:
    """Devuelve (nombre_corto, email o '') comparando palabras del nombre con el autor del post."""
    sin_tildes = lambda s: S.unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    a = sin_tildes(S.re.sub(r"\(.*?\)", "", autor))
    for nombre, mail in contactos.items():
        if all(w in a for w in sin_tildes(nombre).split()):
            return nombre, mail
    return S.re.sub(r"\b(Lic|Dr|Dra|Ing)\.?\s*", "", S.re.sub(r"\(.*?\)", "", autor)).strip(), ""


def abrir_redaccion(para: str, asunto: str, cuerpo: str):
    import urllib.parse
    import webbrowser
    url = ("https://mail.google.com/mail/?view=cm&fs=1&to=" + urllib.parse.quote(para) +
           "&su=" + urllib.parse.quote(asunto) + "&body=" + urllib.parse.quote(cuerpo))
    webbrowser.open(url)


def _desde():
    for a in sys.argv:
        if a.startswith("--desde="):
            return dt.date.fromisoformat(a.split("=", 1)[1])
    return dt.date(2026, 6, 11)


def _pendientes():
    return [(p, S.faltantes(p)) for p in S.leer_posts() if p["date"] and p["date"] >= _desde()
            if S.faltantes(p) and p["date"] <= dt.date.today()]


def _lista(p, falta):
    f = {"título": "el título y de qué hablaste", "resumen": "el resumen (armamos uno con lo que decía la convocatoria; "
         "pasanos el tuyo o corregí el nuestro)", "slides": "las slides (PDF o link)",
         "fotos": "fotos del evento, si tenés"}
    return f"- \"{p['title']}\" ({p['date']:%d/%m/%Y}): " + "; ".join(f[x] for x in falta) + f"\n  Mirá cómo quedó: {S.url_post(p)}"


def cmd_pedir():
    """Un mail por orador pidiendo slides, fotos y resumen. Abre la redacción de Gmail; no envía nada."""
    contactos = leer_contactos()
    grupos = {}
    for p, falta in _pendientes():
        nombre, mail = buscar_contacto(p["author"], contactos)
        grupos.setdefault((nombre, mail), []).append((p, falta))
    if not grupos:
        print("No hay nada pendiente.")
        return
    ver = "--ver" in sys.argv
    for (nombre, mail), items in grupos.items():
        if mail == "-" or nombre == "Por confirmar":   # "-" en contactos.local.txt = no pedirle nada (ej. vos mismo)
            continue
        cuerpo = (f"Hola {nombre.split()[0]}!\n\nEstamos poniendo al día la página de los seminarios de la 324 "
                  f"({S.SITIO}) y reconstruyendo el archivo del año: había varios seminarios sin cargar y algo "
                  "del material se perdió en el camino. Del seminario que diste nos falta:\n\n" +
                  "\n".join(_lista(p, f) for p, f in items) +
                  "\n\nPodés responder este mail con lo que tengas. ¡Muchas gracias!\n\n"
                  "Equipo organizador de los seminarios 324")
        asunto = "Seminarios 324: te pedimos material de tu seminario"
        print(f"\n=== {nombre} <{mail or 'SIN MAIL: agregalo a contactos.local.txt'}> ===\n{cuerpo}")
        if ver:
            continue
        if si(f"¿Abro el borrador en Gmail para {nombre}? (no se envía solo)"):
            abrir_redaccion(mail, asunto, cuerpo)


def cmd_pedirfotos():
    """Un mail a un organizador (ej. Paula) pidiendo las fotos de los seminarios sin foto."""
    contactos = leer_contactos()
    quien = preguntar("¿A quién? (nombre como figura en contactos.local.txt)", "Paula")
    mail = next((m for n, m in contactos.items() if quien.lower() in n.lower()), "")
    sin = [(p, f) for p, f in _pendientes() if "fotos" in f]
    cuerpo = ("Hola!\n\nEstoy reconstruyendo la página de los seminarios y se me borraron las fotos de WhatsApp. "
              "¿Tenés fotos de estos seminarios? Si podés, mandámelas (con la fecha en el nombre o en el mensaje):\n\n" +
              "\n".join(f"- {p['date']:%d/%m/%Y}: {p['title']}" for p, _ in sin) + "\n\n¡Gracias!")
    print(cuerpo)
    if "--ver" not in sys.argv and si("¿Abro el borrador en Gmail?"):
        abrir_redaccion(mail, "Fotos de los seminarios 324", cuerpo)


def cmd_estado():
    p = S.leer_proximo()
    print("proximo.yml:", p or "(vacío)")
    for a in S.generar_includes():
        print("[aviso]", a)


COMANDOS = {"anunciar": cmd_anunciar, "archivar": cmd_archivar, "post": cmd_post,
            "receso": cmd_receso, "sinseminario": cmd_sinseminario, "pedir": cmd_pedir, "pedirfotos": cmd_pedirfotos, "estado": cmd_estado}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args or args[0] not in COMANDOS:
        print(__doc__)
        sys.exit(1)
    COMANDOS[args[0]]()
