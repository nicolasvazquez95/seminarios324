# Instrucciones para quien se haga cargo

Bienvenido/a. Esta carpeta explica cómo mantener la página de los seminarios de becarios de la 324.
La página es un chiste muy sofisticado: se puede (y se debe) mantener con humor, pero que funcione sin dolor.

## Lectura rápida (5 minutos)

1. **[Instalación](instalacion.md):** qué instalar la primera vez (Python, Quarto, Git).
2. **[Flujo del año](flujo-del-anio.md):** qué hacer antes y después de cada seminario, y cómo se abre y se cierra el año.
3. **[Mantenimiento](mantenimiento.md):** cómo está armado el sitio, cómo corregir un post, problemas frecuentes.
4. **[Traspaso](traspaso.md):** cuentas, accesos y servicios externos de los que depende la página.

## La idea en una línea

Todo se maneja con un solo programa, `nuevo.py`, que está en la raíz del repo:

```powershell
python nuevo.py anunciar   # antes del seminario: anuncia y arma el mail para la lista
python nuevo.py archivar   # después: convierte el anuncio en post (fotos, slides) y publica
```

El resto (`post`, `receso`, `sinseminario`, `pedir`, `estado`) son para casos especiales y están explicados en el [flujo del año](flujo-del-anio.md).

## Reglas de oro

- **Las fotos, slides y resúmenes se piden a los oradores.** No hace falta que los inventes: `python nuevo.py pedir` arma los mails.
- **Los mails personales no van al repositorio** (es público). Se guardan en `contactos.local.txt`, que Git ignora.
- **No edites a mano `docs/` ni `_generated/`:** los genera Quarto y el script.
- **Ante la duda, `python nuevo.py estado`** te dice qué hay anunciado y qué falta.
