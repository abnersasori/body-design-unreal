#!/usr/bin/env python3
"""
Descarga, verifica por SHA-256 y descomprime los 5 paquetes publicos de Body Design Unreal
desde GitHub Releases (v1.0.0) SIN requerir token ni autenticacion (repositorio publico),
adapta las rutas locales de todos los guiones e instala opcionalmente las dependencias Python/Node.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "ASSETS_MANIFEST.json"


def lp(p: Path) -> str:
    s = os.path.abspath(str(p))
    if os.name == "nt" and not s.startswith("\\\\?\\"):
        return "\\\\?\\" + s
    return s


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(lp(p), "rb") as f:
        while b := f.read(4 * 1024 * 1024):
            h.update(b)
    return h.hexdigest()


def download_file(url: str, dest: Path, expected_bytes: int):
    print(f"  Descargando {dest.name} ({expected_bytes / (1024*1024):.1f} MB)...")
    req = urllib.request.Request(url, headers={"User-Agent": "body-design-unreal-installer"})
    tmp = dest.with_suffix(".part")
    with urllib.request.urlopen(req, timeout=900) as resp, open(lp(tmp), "wb") as out:
        done = 0
        while chunk := resp.read(4 * 1024 * 1024):
            out.write(chunk)
            done += len(chunk)
            pct = (done * 100.0 / expected_bytes) if expected_bytes else 0
            print(f"\r    {done / (1024*1024):6.1f} / {expected_bytes / (1024*1024):6.1f} MB ({pct:5.1f}%)", end="", flush=True)
    print()
    if os.path.exists(lp(dest)):
        os.remove(lp(dest))
    os.replace(lp(tmp), lp(dest))


def ajustar_rutas_locales():
    raiz = ROOT.as_posix()
    ue_default = os.environ.get("UE_5_9_ROOT", "C:/Program Files/Epic Games/UE_5.9").replace("\\", "/")
    home = Path.home().as_posix()
    exts = {".py", ".sh", ".bat", ".ps1", ".mjs", ".json", ".md"}
    ajustados = 0
    for sub in ("Unreal/Guiones", "Unreal/Organos", "Unreal/Caminar", "Unreal/Grafo/guiones", "Unreal_complemento"):
        sp = ROOT / sub
        if not sp.exists():
            continue
        for f in sp.rglob("*"):
            if f.is_file() and f.suffix.lower() in exts and f.stat().st_size < 2_000_000:
                try:
                    txt = f.read_text("utf-8")
                except UnicodeDecodeError:
                    continue
                nuevo = (
                    txt.replace("@BODY_DESIGN_ROOT@", raiz)
                       .replace("@UE_5_9_ROOT@", ue_default)
                       .replace("@USER_HOME@", home)
                )
                if nuevo != txt:
                    f.write_text(nuevo, "utf-8")
                    ajustados += 1
    if ajustados:
        print(f"  [OK] {ajustados} guiones ajustados a la ruta local {raiz}")


def instalar_dependencias_reconstruccion():
    req_file = ROOT / "requirements.txt"
    if req_file.is_file():
        print("\n[DEPS] Instalando dependencias de Python desde requirements.txt...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(req_file)], check=True)
        print("  [OK] Dependencias de Python listas.")
    tools_dir = ROOT / "Unreal_complemento" / "3_origen_modelos" / "work" / "tools"
    npm_cmd = shutil.which("npm")
    if tools_dir.is_dir() and (tools_dir / "package.json").is_file():
        if npm_cmd:
            print("\n[DEPS] Instalando dependencias Node.js (glTF-Transform, meshoptimizer, puppeteer-core)...")
            cmd = [npm_cmd, "ci"] if (tools_dir / "package-lock.json").is_file() else [npm_cmd, "install"]
            subprocess.run(cmd, cwd=str(tools_dir), check=True)
            print("  [OK] Dependencias Node.js listas.")
        else:
            print("  [INFO] Node.js/npm no esta en PATH (solo necesario si deseas ejecutar los .mjs de 3_origen_modelos).")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--desde", type=Path, help="Carpeta local con los .zip descargados para instalar sin Internet")
    ap.add_argument("--verificar", action="store_true", help="Solo comprobar SHA-256 de paquetes o archivos instalados")
    ap.add_argument("--instalar-dependencias", action="store_true", help="Instalar tambien requirements.txt (pip) y paquetes Node.js de reconstruccion")
    opt = ap.parse_args()

    doc = json.loads(MANIFEST.read_text("utf-8"))
    repo_full = doc["repository"]
    tag = doc["release_tag"]
    packs = doc["packages"]

    cache_dir = opt.desde if opt.desde else (ROOT / ".cache_body_design_release")
    if not opt.desde and not opt.verificar:
        cache_dir.mkdir(parents=True, exist_ok=True)

    pendientes = 0
    for pack in packs:
        zname = pack["zip_name"]
        marker = ROOT / pack["check_file"]
        if os.path.isfile(lp(marker)) and os.stat(lp(marker)).st_size == pack["check_size"]:
            print(f"[OK] Paquete ya instalado: {zname}")
            continue
        if opt.verificar:
            print(f"[PENDIENTE] Falta instalar: {zname} ({pack['check_file']})")
            pendientes += 1
            continue

        zpath = cache_dir / zname
        need_dl = True
        if os.path.isfile(lp(zpath)) and os.stat(lp(zpath)).st_size == pack["zip_bytes"]:
            if sha256_file(zpath) == pack["zip_sha256"]:
                need_dl = False
        if need_dl:
            if opt.desde:
                raise FileNotFoundError(f"No se encontro {zpath} valido en --desde {opt.desde}")
            url = f"https://github.com/{repo_full}/releases/download/{tag}/{zname}"
            download_file(url, zpath, pack["zip_bytes"])

        got_sha = sha256_file(zpath)
        if got_sha != pack["zip_sha256"]:
            raise RuntimeError(f"SHA-256 invalido en {zname}: esperado {pack['zip_sha256']}, obtenido {got_sha}")

        print(f"  Extrayendo {zname}...")
        with zipfile.ZipFile(lp(zpath), "r") as zf:
            for member in zf.infolist():
                out_p = ROOT / member.filename
                if member.is_dir():
                    os.makedirs(lp(out_p), exist_ok=True)
                else:
                    os.makedirs(lp(out_p.parent), exist_ok=True)
                    with zf.open(member, "r") as src_f, open(lp(out_p), "wb") as dst_f:
                        shutil.copyfileobj(src_f, dst_f)

    if opt.verificar:
        return 1 if pendientes else 0

    if not opt.desde and os.path.isdir(lp(cache_dir)):
        shutil.rmtree(lp(cache_dir), ignore_errors=True)

    ajustar_rutas_locales()
    if opt.instalar_dependencias:
        instalar_dependencias_reconstruccion()

    print("\n[LISTO] Body Design Unreal preparado al 100%.")
    print("  - Ejecutar aplicacion DirectX 12: Abrir_Body_Design.cmd")
    print("  - Abrir proyecto Unreal 5.9:      Abrir_Proyecto_Unreal.cmd")
    print("  - Instalar deps Python/Node:      Instalar_Dependencias.cmd")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
