from __future__ import annotations
import argparse
import ast
import importlib.util
import subprocess
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DIRECTORIOS = ("core", "ui", "utils", "tests", "scripts")
ARCHIVOS_RAIZ = ("main.py",)
def recolectar_py() -> list[Path]:
    archivos: list[Path] = []
    for nombre in ARCHIVOS_RAIZ:
        ruta = ROOT / nombre
        if ruta.exists():
            archivos.append(ruta)
    for carpeta in DIRECTORIOS:
        base = ROOT / carpeta
        if base.exists():
            archivos.extend(sorted(base.rglob("*.py")))
    return archivos
def auditar_sintaxis_y_docstrings(archivos: list[Path]) -> tuple[list[str], list[str]]:
    errores_sintaxis: list[str] = []
    avisos_docstring: list[str] = []
    for ruta in archivos:
        rel = ruta.relative_to(ROOT)
        fuente = ruta.read_text(encoding="utf-8")
        try:
            arbol = ast.parse(fuente, filename=str(rel))
        except SyntaxError as exc:
            errores_sintaxis.append(f"{rel}:{exc.lineno}: {exc.msg}")
            continue
        if not ast.get_docstring(arbol):
            avisos_docstring.append(f"{rel}: falta docstring de módulo")
        for nodo in ast.walk(arbol):
            if isinstance(nodo, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if not nodo.name.startswith("_") and not ast.get_docstring(nodo):
                    avisos_docstring.append(f"{rel}:{nodo.lineno}: '{nodo.name}' sin docstring")
    return errores_sintaxis, avisos_docstring
def ejecutar_black(aplicar_fix: bool) -> int:
    if importlib.util.find_spec("black") is None:
        print("[error] Black no está instalado. Instala con: pip install black")
        return 2
    cmd = [sys.executable, "-m", "black", "--line-length", "88"]
    if not aplicar_fix:
        cmd.append("--check")
        cmd.append("--diff")
    cmd.extend([str(ROOT / d) for d in DIRECTORIOS if (ROOT / d).exists()])
    for nombre in ARCHIVOS_RAIZ:
        ruta = ROOT / nombre
        if ruta.exists():
            cmd.append(str(ruta))
    try:
        resultado = subprocess.run(cmd, cwd=ROOT, check=False)
        return resultado.returncode
    except FileNotFoundError:
        print("[error] No se pudo invocar Black. Instala con: pip install black")
        return 2
def main() -> int:
    parser = argparse.ArgumentParser(description="Auditoría PEP 8 y documentación del proyecto.")
    parser.add_argument("--fix", action="store_true", help="Formatea los archivos con Black.")
    args = parser.parse_args()
    archivos = recolectar_py()
    print(f"Archivos Python encontrados: {len(archivos)}")
    errores_sintaxis, avisos_docstring = auditar_sintaxis_y_docstrings(archivos)
    if errores_sintaxis:
        print("\n[FALLO] Errores de sintaxis:")
        for err in errores_sintaxis:
            print(f"  - {err}")
    else:
        print("[OK] Sintaxis válida en todos los archivos.")
    if avisos_docstring:
        print(f"\n[AVISO] {len(avisos_docstring)} elementos sin docstring:")
        for av in avisos_docstring[:25]:
            print(f"  - {av}")
        if len(avisos_docstring) > 25:
            print(f"  ... y {len(avisos_docstring) - 25} más.")
    else:
        print("[OK] Todos los módulos, clases y funciones públicas tienen docstring.")
    print("\n=== Verificación Black (PEP 8) ===", flush=True)
    codigo_black = ejecutar_black(aplicar_fix=args.fix)
    return 1 if (errores_sintaxis or codigo_black != 0) else 0
if __name__ == "__main__":
    raise SystemExit(main())