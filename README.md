# seminarios324

Repositorio para alojar la página web de los seminarios de becarios organizados por la oficina 324 de FAMAF, UNC.

Aquí encontrarás información sobre los próximos seminarios, así como archivos y recursos de seminarios anteriores.

![Flyer](https://nicolasvazquez95.github.io/seminarios324/assets/flyer2.png)

## Sitio web

Anteriormente, el sitio web fue construido con [Jekyll](https://jekyllrb.com/) y alojado en GitHub Pages. En 2026, hicimos una mudanza a [Quarto](https://quarto.org/).

Puedes ver la versión en línea del sitio web en [https://nicolasvazquez95.github.io/seminarios324/](https://nicolasvazquez95.github.io/seminarios324/).

> **¿Te hiciste cargo de la página?** Empezá por [`instrucciones/`](instrucciones/README.md).

## Cargar seminarios (flujo normal)

Requiere Python 3 y Quarto. Desde la carpeta del repo:

```powershell
python nuevo.py anunciar   # pide los datos, arma el mail para la lista, actualiza la portada y publica
python nuevo.py archivar   # después del seminario: crea el post (fotos y slides) y publica
python nuevo.py post       # seminario ya dado / invitado, sin pasar por "anunciar"
python nuevo.py receso     # portada sin próximo seminario
python nuevo.py estado     # qué hay anunciado y avisos (huecos, posts por revisar)
```

Cada comando compila con Quarto y pregunta antes de hacer commit y push. `--no-push` solo compila.
El próximo seminario vive en `proximo.yml`; el contador de la portada se calcula solo desde los posts
(campo `numero`). Los posts con `revisar: true` tienen contenido reconstruido de los mails.

### Estructura

- `instrucciones/`: guía para quien administre la página (instalación, flujo del año, traspaso).
- `nuevo.py` y `scripts/`: herramientas de carga. `scripts/prerender.py` corre solo antes de cada `quarto render`.
- `proximo.yml`: seminario anunciado. `_generated/`: bloques que arma el script (no se editan).
- `posts/AAAA/`: un `.qmd` por seminario. `archivo.qmd`, `ideario.qmd`, `about.qmd`, `index.qmd`: páginas.
- `assets/`: imágenes, slides y fotos. `docs/`: sitio compilado (lo sirve GitHub Pages).
- `_old_web/`: versión anterior en Jekyll.
