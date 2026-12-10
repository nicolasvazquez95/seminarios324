# Flujo del año

Todos los comandos se corren en la carpeta del repo. Cada comando que publica **compila con Quarto y te
pregunta antes de hacer commit y push**. Con `--no-push` solo compila (para probar) y con `--yes` no pregunta.

## Un seminario normal (semana a semana)

### 1. Antes: anunciar

```powershell
python nuevo.py anunciar
```

Te pregunta título, orador/a, fecha (por defecto el próximo jueves), hora, lugar y un resumen opcional. Después:

- Guarda todo en `proximo.yml`, que es lo que muestra la portada.
- Imprime (y copia al portapapeles) el **mail para la lista** `seminarios324@googlegroups.com`. Pegalo y mandalo.
- Compila y, si confirmás, publica.

Si el orador todavía no tiene título, ponele uno provisional: se puede editar `proximo.yml` a mano y volver a publicar.

### 2. Después: archivar

```powershell
python nuevo.py archivar
```

Convierte el seminario anunciado en un post dentro de `posts/AAAA/`. Te pide:

- Resumen (pegalo en una sola línea) y categorías (separadas por coma).
- **Fotos del evento:** arrastrá cada archivo a la ventana o pegá su ruta. Se copian a `assets/posts/photos/`.
- **Slides:** un link (por ejemplo de Google Slides) o la ruta a un PDF, que se copia a `assets/posts/slides/`.

El número de seminario se calcula solo (el siguiente al último). La portada vuelve a "receso" hasta el próximo anuncio y
el contador de seminarios se actualiza solo.

> Conviene archivar el mismo día o al día siguiente: las fotos de WhatsApp se pierden con facilidad.

## Casos especiales

| Situación | Comando |
|---|---|
| Seminario sin anuncio previo, invitado, o que se cargó tarde | `python nuevo.py post` |
| Un jueves sin seminario (feriado, marcha, sin quórum, suspendido) | `python nuevo.py sinseminario` |
| Terminó el año o no hay nada anunciado | `python nuevo.py receso` |
| Ver qué falta o qué está raro | `python nuevo.py estado` |
| Pedir slides/fotos/resumen a los oradores | `python nuevo.py pedir` |

### Por qué importa `sinseminario`

`estado` te avisa si hay una semana sin seminario que no se explicó ("huecos"). Cada jueves sin seminario se anota en
`sin_seminario.txt` (con su motivo, o como rango, por ejemplo para el receso invernal) y el aviso desaparece.

### Pedir material a los oradores

```powershell
python nuevo.py pedir --ver            # solo mostrar los mails, sin abrir nada
python nuevo.py pedir                  # te pregunta orador por orador
python nuevo.py pedir --solo=Claudio   # solo uno
python nuevo.py pedir --desde=2026-03-01
```

Abre una ventana de redacción de Gmail con el mensaje ya armado. **No envía nada solo**: vos revisás y apretás "Enviar".
Pide únicamente lo que le falta a cada post (resumen reconstruido, slides, fotos). Necesita los mails en
`contactos.local.txt` (ver [instalación](instalacion.md)). Para probar sin molestar a nadie usá `--para=tu@correo`: manda todo a esa dirección.

## Abrir el año (marzo)

1. Revisá `proximo.yml` y los textos de `about.qmd` e `index.qmd`: ¿siguen valiendo?
2. Mandá el "Eximio correo inaugural" a la lista (los de años anteriores están en el archivo del grupo de Google).
3. Anunciá el primer seminario con `python nuevo.py anunciar`.

## Cerrar el año (diciembre)

1. Archivá los seminarios pendientes (`archivar` o `post`).
2. Anunciá el brindis: editá `proximo.yml` (título, fecha) o usá `anunciar`.
3. Pasada la fecha, corré `python nuevo.py receso` para dejar un mensaje de receso en la portada.
4. Corré `python nuevo.py estado` y resolvé lo pendiente: posts con `revisar: true`, números repetidos o saltados, huecos sin explicar.
5. Pedí slides y fotos que falten con `python nuevo.py pedir`.

## Numeración

Cada post tiene un campo `numero` en su encabezado (`numero: 32`). El contador de la portada usa el más alto.
Si se carga un seminario atrasado y hay que **renumerar**, editá el `numero` de cada post afectado y también la línea
`*Seminario #N*` del cuerpo. `estado` avisa si hay números repetidos o saltados. Los seminarios especiales o "prohibidos"
de `archivo.qmd` (por ejemplo el #6 y el #13) no cuentan como huecos.
