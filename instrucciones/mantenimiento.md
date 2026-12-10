# Mantenimiento

## Cómo está armado el sitio

El sitio es un proyecto de [Quarto](https://quarto.org/) (HTML estático). No hay servidor ni base de datos propios.

```
nuevo.py              programa que usás para todo (ver flujo-del-anio.md)
scripts/              lógica del programa; prerender.py corre solo antes de cada quarto render
proximo.yml           el seminario anunciado (lo lee la portada)
sin_seminario.txt     jueves sin seminario, con motivo
contactos.local.txt   mails de oradores (NO se sube a Git; lo creás vos)
posts/AAAA/           un archivo .qmd por seminario
index.qmd             portada
archivo.qmd           listado completo + seminarios invitados y "prohibidos" (escritos a mano)
ideario.qmd           ideas flotantes (usa un Google Apps Script)
about.qmd             "Sobre nosotros"
styles.css            estilos propios
_quarto.yml           configuración del sitio
assets/               imágenes, slides, fotos
_generated/           bloques que arma el script (no se editan)
docs/                 sitio compilado: lo sirve GitHub Pages (no se edita a mano)
_old_web/             versión anterior en Jekyll, solo de archivo
```

## Un post, por dentro

Es un `.qmd` (Markdown con un encabezado). Ejemplo mínimo:

```markdown
---
title: "Título del seminario"
author: "Nombre Apellido (grupo)"
date: "2026-06-25"
numero: 26
categories: [2026, historia, deportes]
---

## Resumen
Texto del resumen.

## Datos

**Hora:** 14:00 hs

**Lugar:** Oficina 324, FAMAF

*Seminario #26*

## El evento

![](/assets/posts/photos/2026-06-25.jpeg){fig-align="center" width="1280"}
```

- Para **corregir un post**, editá el `.qmd`, corré `quarto render` y publicá (ver abajo).
- Una **imagen de portada** (la que sale en el archivo) va arriba del resumen: `![](/assets/posts/front/archivo.png)`.
- La línea `revisar: true` en el encabezado marca contenido reconstruido de los mails. Se borra al revisarlo. `estado` lista los posts que la tienen.

## Publicar a mano (sin `nuevo.py`)

```powershell
quarto render
git add -A
git commit -m "Describí el cambio"
git push
```

GitHub Pages tarda 1 o 2 minutos en reflejar el cambio.

## Problemas frecuentes

**`quarto` o `python` no se reconocen.** No están en el PATH: reinstalá y reabrí la terminal.

**La portada no muestra el contador o el próximo seminario.** Corré `quarto render` desde la raíz del repo: el script
`scripts/prerender.py` genera `_generated/` justo antes de compilar. Si falla, se ve el error al principio de la salida.

**`proximo.yml` vencido.** Si la fecha anunciada ya pasó, la portada muestra el mensaje de receso y `estado` te avisa.
Usá `archivar` (si el seminario se dio) o `receso`.

**El mail de pedido no abre.** `pedir` usa el navegador predeterminado y la cuenta de Gmail que tenga abierta. Probá con
`python nuevo.py pedir --ver` y copiá el texto a mano.

**Una foto no se ve.** Revisá que la ruta empiece con `/assets/posts/photos/` y que el archivo exista. Las fotos pesadas
(más de 1 o 2 MB) conviene achicarlas antes de subirlas.

**Cambié algo y el sitio publicado no cambió.** Faltó `quarto render` antes del commit (los cambios van en `docs/`), o faltó el push.

## Ideario

El ideario (`ideario.qmd`) guarda las ideas en una hoja de Google a través de un Google Apps Script cuya URL está dentro del archivo
(constante `API_URL`). Si la herramienta deja de responder, el sitio muestra un mensaje de error pero el resto sigue andando.
Las ideas escritas por el público se muestran como texto plano (nunca como HTML).
Si querés mejorarlo (votos, moderación, filtros anti-spam), hay que modificar el Apps Script: ver [traspaso](traspaso.md).

## Convenciones

- Nombres de archivo: `MM-DD-Palabras-del-titulo.qmd`, dentro de `posts/AAAA/`.
- Fecha en el encabezado en formato `AAAA-MM-DD`.
- Categorías: el año primero, después temas en minúsculas.
- Hora y lugar por defecto: `14:00 hs` y `Oficina 324, FAMAF` (se cambian en `scripts/seminarios.py`).
- Los carteles, fotos y slides van en `assets/posts/{front,photos,slides}/`.
