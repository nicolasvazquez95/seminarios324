"""Hook de Quarto (pre-render): genera _generated/proximo.md y _generated/contador.md."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seminarios

for aviso in seminarios.generar_includes():
    print(f"[aviso] {aviso}")
