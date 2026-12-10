# Instalación (primera vez)

Necesitás tres programas. Todos son gratuitos.

| Programa | Para qué | Cómo verificar |
|---|---|---|
| [Git](https://git-scm.com/) | Bajar y subir el repo | `git --version` |
| [Python 3](https://www.python.org/) (3.10 o más) | Correr `nuevo.py` | `python --version` |
| [Quarto](https://quarto.org/docs/get-started/) | Compilar el sitio | `quarto --version` |

`nuevo.py` **no necesita instalar paquetes de Python**: usa solo la librería estándar.

## Pasos

1. Clonar el repo y entrar a la carpeta:

   ```powershell
   git clone https://github.com/nicolasvazquez95/seminarios324.git
   cd seminarios324
   ```

2. Verificar que anda:

   ```powershell
   python nuevo.py estado
   quarto render
   ```

   `quarto render` compila todo el sitio en la carpeta `docs/` (tarda un rato la primera vez).

3. Para ver el sitio en tu máquina:

   ```powershell
   python -m http.server 8000 --directory docs
   ```

   y abrí <http://localhost:8000>. Después de cualquier cambio hay que volver a correr `quarto render` y recargar.

4. Crear tu archivo de contactos (opcional, para pedir material a los oradores): copiá el formato de abajo en
   `contactos.local.txt`, en la raíz del repo. Está en `.gitignore`, así que **nunca se sube**.

   ```text
   Nombre Apellido: correo@ejemplo.com
   Otra Persona: otra@ejemplo.com
   Quien No Queres Que Reciba Pedidos: -
   ```

## Permisos

Para publicar necesitás permiso de escritura en el repositorio de GitHub (ver [traspaso](traspaso.md)).
El sitio se publica desde la rama `main`, carpeta `docs/`.
