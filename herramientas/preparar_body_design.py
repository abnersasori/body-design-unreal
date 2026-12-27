#!/usr/bin/env python3
"""
Descarga, verifica por SHA-256 y descomprime los paquetes publicos de Body Design Unreal
desde GitHub Releases (v1.0.0) SIN requerir token ni autenticacion (repositorio publico),
y adapta las rutas locales de los guiones auxiliares.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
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


def ajustar_rutas_locales():
    raiz = ROOT.as_posix()
    ue_default = os.environ.get("UE_5_9_ROOT", "C:/Program Files/Epic Games/UE_5.9").replace("\\", "/")
    home = Path.home().as_posix()
    exts = {".py", ".sh", ".bat", ".ps1", ".mjs", ".json", ".md"}
    ajustados = 0
    for sub in ("Unreal/Guiones", "Unreal/Organos", "Unreal/Caminar", "Unreal/Grafo/guiones"):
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


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--desde", type=Path, help="Carpeta local con los .zip descargados para instalar sin Internet")
    ap.add_argument("--verificar", action="store_true", help="Solo comprobar SHA-256 de paquetes o archivos instalados")
    opt = ap.parse_args()

    doc = json.loads(MANIFEST.read_text("utf-8"))
    repo_full = doc["repository"]
    tag = doc["release_tag"]
    packs = doc["packages"]

    cache_dir = opt.desde if opt.desde else (ROOT / ".cache_body_design_release")
    if not opt.desde and not opt.verificar:
        cache_dir.mkdir(parents=True, exist_ok=True)

    for pack in packs:
        zname = pack["zip_name"]
        marker = ROOT / pack["check_file"]
        if os.path.isfile(lp(marker)) and os.stat(lp(marker)).st_size == pack["check_size"]:
            print(f"[OK] Paquete ya instalado: {zname}")
            continue
        if opt.verificar:
            print(f"[PENDIENTE] Falta instalar paquete: {zname} (marcador: {pack['check_file']})")
            continue

        zp = cache_dir / zname
        if not (os.path.isfile(lp(zp)) and os.stat(lp(zp)).st_size == pack["zip_bytes"] and sha256_file(zp) == pack["zip_sha256"]):
            if opt.desde:
                raise RuntimeError(f"No se encontro o no coincide SHA-256 de {zp}")
            url = f"https://github.com/{repo_full}/releases/download/{tag}/{zname}"
            print(f"Descargando paquete publico {zname} ({pack['zip_bytes']/(1024*1024):.1f} MB) desde {url} ...")
            req = urllib.request.Request(url, headers={"User-Agent": "BodyDesign-Installer"})
            with urllib.request.urlopen(req, timeout=900) as resp, open(lp(zp), "wb") as out:
                shutil.copyfileobj(resp, out, length=4 * 1024 * 1024)
            if sha256_file(zp) != pack["zip_sha256"]:
                raise RuntimeError(f"Error de integridad SHA-256 al descargar {zname}")

        print(f"Descomprimiendo {zname} ...")
        with zipfile.ZipFile(lp(zp), "r") as zf:
            for member in zf.infolist():
                if member.is_dir():
                    continue
                dest_p = ROOT / member.filename
                os.makedirs(lp(dest_p.parent), exist_ok=True)
                with zf.open(member) as src_f, open(lp(dest_p), "wb") as dst_f:
                    shutil.copyfileobj(src_f, dst_f, length=4 * 1024 * 1024)
        if not opt.desde:
            os.remove(lp(zp))

    if not opt.desde and os.path.exists(lp(cache_dir)):
        shutil.rmtree(lp(cache_dir), ignore_errors=True)

    if not opt.verificar:
        ajustar_rutas_locales()
        exe = ROOT / "Unreal" / "Salida_nueva" / "Windows" / "BodyDesign.exe"
        if os.path.isfile(lp(exe)):
            print(f"\n[LISTO] Body Design Unreal instalado correctamente: {exe}")
            print("Ejecuta .\\Abrir_Body_Design.cmd para iniciar la aplicacion DirectX 12.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
