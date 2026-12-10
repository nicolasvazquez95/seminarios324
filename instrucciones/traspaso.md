# Traspaso: cuentas y servicios

Lo que sigue vive **fuera** de este repositorio. Quien herede la página necesita acceso a todo esto
(o reemplazarlo). Marcá cada ítem cuando esté entregado.

> No escribas contraseñas ni mails personales en este archivo: el repositorio es público.

| Servicio | Para qué sirve | Qué hay que traspasar | Entregado |
|---|---|---|---|
| **GitHub** (repo `seminarios324`) | Código y sitio publicado | Dueño del repositorio, o permiso de escritura a la nueva persona | ☐ |
| **GitHub Pages** | Publica el sitio | Se sirve desde la rama `main`, carpeta `/docs` (Settings → Pages) | ☐ |
| **Google Groups `seminarios324`** | Lista de correo del ciclo | Rol de propietario/a del grupo; la lista de miembros se administra ahí | ☐ |
| **Formulario de suscripción** (Google Forms, el del QR de la portada) | Altas a la lista de difusión | Compartir la edición del formulario y de su hoja de respuestas | ☐ |
| **Hoja de contactos de participantes** (Google Sheets) | Mails de becarios y oradores | Compartir la hoja | ☐ |
| **Google Apps Script del ideario** | Guarda y sirve las ideas del Ideario | Compartir el proyecto de Apps Script y la hoja que usa; la URL publicada está en `ideario.qmd` (`API_URL`) | ☐ |
| **Presentaciones en Google Slides** | Slides de algunos seminarios | Quedan linkeadas desde cada post; si se borra la cuenta se rompen los links | ☐ |

## Pasos para el traspaso

1. Sumar a la nueva persona como colaboradora del repositorio (Settings → Collaborators) y, cuando se retire quien lo administra,
   transferir la propiedad o dejar a alguien más como administrador/a.
2. Hacerla **propietaria o administradora** del Google Group (si no, no puede dar de alta ni de baja gente).
3. Compartir el formulario, la hoja y el Apps Script **con su cuenta personal**, y mejor con una cuenta institucional
   que dure más que una beca.
4. Pedirle que haga la prueba completa con `--no-push`:

   ```powershell
   python nuevo.py estado
   python nuevo.py anunciar --no-push
   ```

   Y después que borre ese anuncio de prueba (`python nuevo.py receso --no-push`).
5. Pasarle el archivo `contactos.local.txt` por un canal privado (no por Git): no está en el repo.

## Quién es quién

Anotá acá (sin datos sensibles) quién administra qué en cada período:

| Período | Responsable de la página | Responsable de la lista |
|---|---|---|
| 2025-2026 | Nicolás Vazquez | Nicolás Vazquez |

## Si algo se rompe y no hay nadie

La página es un sitio estático: aunque nadie la mantenga, sigue publicada tal como está. Lo único que se vuelve viejo es la portada
(el contador y el último anuncio). Para volver a ponerla al día alcanza con instalar lo de [instalación](instalacion.md) y correr
`python nuevo.py estado`.
