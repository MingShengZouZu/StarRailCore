#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""StarRailCore 三层按需分包与 manifest.json 打包脚本（零外部依赖）。

产物（默认输出至 dist/）：
  - core-meta.zip        + core-meta.zip.sha256      （全生态必装：data.json / data.js / trace-data.js / srdata.js）
  - icons-common.zip     + icons-common.zip.sha256   （Calc + OCR + 图鉴列表共用：assets/icon/**）
  - art-hd.zip           + art-hd.zip.sha256         （MagicData 视觉图鉴按需：assets/image/** + assets/bg/**）
  - manifest.json                                    （独立 Release 资产，schema: "starrail-core-v1"，避免循环哈希）

用法：
  python scripts/pack.py                             # 校验后打包至 dist/
  python scripts/pack.py --no-validate               # 跳过 validate.py 门禁
  python scripts/pack.py --out <dir>                 # 指定输出目录
  python scripts/pack.py --version 1.4.2             # 覆盖 VERSION 文件版本号
  python scripts/pack.py --game-version 3.x          # 覆盖游戏版本号
  python scripts/pack.py --install-local             # 打包后同步解压安装至本机 <dataRoot>/data/
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BUILD_DIR = os.path.join(ROOT, "build")
DEFAULT_OUT_DIR = os.path.join(ROOT, "dist")
SDK_SRDATA = os.path.join(ROOT, "sdk", "srdata.js")
STATIC_DIR = os.path.join(ROOT, "static")

SCHEMA = "starrail-core-v1"
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)
CORE_META_FILES = ("data.json", "data.js", "trace-data.js", "srdata.js")


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _resolve_core_data_dir() -> str:
    """按 StarRailHub 统一优先级定位本机 <dataRoot>/data/。

    1. STARRAIL_DATA_DIR（直接指向 data 目录）
    2. STARRAIL_HUB_HOME -> <STARRAIL_HUB_HOME>/data
    3. %LOCALAPPDATA%\\StarRailHub\\bootstrap.json -> <dataRoot>/data
    """
    direct = (os.environ.get("STARRAIL_DATA_DIR") or "").strip()
    if direct:
        return os.path.abspath(direct)
    hub_home = (os.environ.get("STARRAIL_HUB_HOME") or "").strip()
    if hub_home:
        return os.path.join(os.path.abspath(hub_home), "data")
    local_app = os.environ.get("LOCALAPPDATA") or ""
    if local_app:
        bp = os.path.join(local_app, "StarRailHub", "bootstrap.json")
        if os.path.isfile(bp):
            try:
                with open(bp, encoding="utf-8") as f:
                    cfg = json.load(f)
                data_root = (cfg.get("dataRoot") or "").strip()
                if data_root:
                    return os.path.join(os.path.abspath(data_root), "data")
            except Exception:
                pass
    return ""


def _collect_core_meta(build_dir: str) -> list:
    files = []
    missing = []
    for name in CORE_META_FILES:
        ap = os.path.join(build_dir, name)
        if not os.path.isfile(ap) and name == "srdata.js" and os.path.isfile(SDK_SRDATA):
            ap = SDK_SRDATA
        if os.path.isfile(ap):
            files.append((name, ap))
        else:
            missing.append(name)
    if missing:
        raise FileNotFoundError(
            f"core-meta 缺少必要文件：{', '.join(missing)}（请先运行 python scripts/build.py）"
        )
    return files


def _collect_tree(build_dir: str, sub_rel: str) -> list:
    entries = {}
    # 若 static/ 下有兜底静态素材（如 assets/bg/starfield.png），先收录再由 build/ 覆盖
    static_base = os.path.join(STATIC_DIR, *sub_rel.split("/"))
    if os.path.isdir(static_base):
        for root, _dirs, names in os.walk(static_base):
            for name in sorted(names):
                ap = os.path.join(root, name)
                rel = os.path.relpath(ap, STATIC_DIR).replace(os.sep, "/")
                entries[rel] = ap

    base_dir = os.path.join(build_dir, *sub_rel.split("/"))
    if os.path.isdir(base_dir):
        for root, _dirs, names in os.walk(base_dir):
            for name in sorted(names):
                ap = os.path.join(root, name)
                rel = os.path.relpath(ap, build_dir).replace(os.sep, "/")
                entries[rel] = ap

    return sorted(entries.items(), key=lambda x: x[0])


def _write_zip(zpath: str, entries: list) -> dict:
    os.makedirs(os.path.dirname(os.path.abspath(zpath)), exist_ok=True)
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for arcname, ap in entries:
            zi = zipfile.ZipInfo(filename=arcname, date_time=FIXED_ZIP_TIME)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = 0o644 << 16
            with open(ap, "rb") as src:
                z.writestr(zi, src.read())
    digest = _sha256(zpath)
    size = os.path.getsize(zpath)
    with open(zpath + ".sha256", "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{digest}  {os.path.basename(zpath)}\n")
    return {
        "asset": os.path.basename(zpath),
        "sha256": digest,
        "size": size,
        "files": len(entries),
    }


def _read_version() -> str:
    vp = os.path.join(ROOT, "VERSION")
    if os.path.isfile(vp):
        with open(vp, encoding="utf-8") as f:
            ver = f.read().strip()
            if ver:
                return ver
    return "1.0.0"


def _read_game_version(build_dir: str) -> str:
    dp = os.path.join(build_dir, "data.json")
    if os.path.isfile(dp):
        try:
            with open(dp, encoding="utf-8") as f:
                meta = json.load(f).get("meta") or {}
            return str(meta.get("gameVersion") or meta.get("generatedAt") or "")
        except Exception:
            pass
    return ""


def run_validate() -> bool:
    vscript = os.path.join(ROOT, "scripts", "validate.py")
    if not os.path.isfile(vscript):
        return True
    print("== 运行数据校验门禁 (scripts/validate.py) ==")
    proc = subprocess.run([sys.executable, vscript], cwd=ROOT)
    return proc.returncode == 0


def build_packs(build_dir: str, out_dir: str, version: str = "", game_version: str = "") -> dict:
    os.makedirs(out_dir, exist_ok=True)
    ver = version or _read_version()
    gver = game_version or _read_game_version(build_dir)
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    specs = {
        "core-meta": _collect_core_meta(build_dir),
        "icons-common": _collect_tree(build_dir, "assets/icon"),
        "art-hd": _collect_tree(build_dir, "assets/image") + _collect_tree(build_dir, "assets/bg"),
    }

    packs_meta = {}
    for name, entries in specs.items():
        if not entries:
            print(f"WARNING: [{name}] 文件列表为空，仍将生成空包（请确认是否跳过了素材下载）", file=sys.stderr)
        zpath = os.path.join(out_dir, f"{name}.zip")
        info = _write_zip(zpath, entries)
        packs_meta[name] = {
            "version": ver,
            "asset": info["asset"],
            "sha256": info["sha256"],
            "size": info["size"],
        }
        print(f"[{name:12s}] {info['files']:4d} files -> {info['asset']:16s} ({info['size'] / 1048576:6.2f} MB)  sha256={info['sha256'][:12]}...")

    manifest = {
        "schema": SCHEMA,
        "version": ver,
        "gameVersion": gver,
        "updatedAt": now_iso,
        "packs": packs_meta,
    }
    mp = os.path.join(out_dir, "manifest.json")
    with open(mp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"[manifest    ] -> {mp}")
    return manifest


def verify_packs(out_dir: str) -> None:
    mp = os.path.join(out_dir, "manifest.json")
    with open(mp, encoding="utf-8") as f:
        manifest = json.load(f)
    assert manifest.get("schema") == SCHEMA, f"schema mismatch: {manifest.get('schema')}"
    for name, info in manifest["packs"].items():
        zp = os.path.join(out_dir, info["asset"])
        sp = zp + ".sha256"
        actual_sha = _sha256(zp)
        actual_size = os.path.getsize(zp)
        assert actual_sha == info["sha256"], f"{name} sha256 mismatch"
        assert actual_size == info["size"], f"{name} size mismatch"
        with open(sp, encoding="utf-8") as f:
            line = f.read().strip()
        assert line == f"{actual_sha}  {info['asset']}", f"{name} .sha256 file mismatch"
    print("[verify      ] manifest.json 与全部 .zip / .sha256 校验通过")


def install_to_dir(out_dir: str, target_data_dir: str) -> None:
    os.makedirs(target_data_dir, exist_ok=True)
    for name in ("core-meta", "icons-common", "art-hd"):
        zp = os.path.join(out_dir, f"{name}.zip")
        if os.path.isfile(zp):
            with zipfile.ZipFile(zp, "r") as z:
                z.extractall(target_data_dir)
    shutil.copy2(os.path.join(out_dir, "manifest.json"), os.path.join(target_data_dir, "manifest.json"))
    print(f"[install     ] 已同步三层数据包与 manifest.json 至 {target_data_dir}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="打包 StarRailCore 三层按需分包与 manifest.json")
    ap.add_argument("--build-dir", default=DEFAULT_BUILD_DIR, help="构建输出目录（默认 build/）")
    ap.add_argument("--out", default=DEFAULT_OUT_DIR, help="打包输出目录（默认 dist/）")
    ap.add_argument("--version", default="", help="底库版本号（默认读取 VERSION）")
    ap.add_argument("--game-version", default="", help="游戏版本标识（默认取 data.json meta）")
    ap.add_argument("--no-validate", action="store_true", help="跳过 validate.py 校验门禁")
    ap.add_argument("--install-local", action="store_true", help="打包后同步解压安装至本机 <dataRoot>/data/")
    args = ap.parse_args(argv)

    if not args.no_validate and not run_validate():
        print("ERROR: validate.py 校验失败，已中止打包", file=sys.stderr)
        return 1

    build_packs(args.build_dir, args.out, version=args.version, game_version=args.game_version)
    verify_packs(args.out)

    if args.install_local:
        dd = _resolve_core_data_dir()
        if not dd:
            print(
                "ERROR: 未检测到 <dataRoot>（请先设置 STARRAIL_DATA_DIR / STARRAIL_HUB_HOME 或配置 %LOCALAPPDATA%\\StarRailHub\\bootstrap.json）",
                file=sys.stderr,
            )
            return 1
        install_to_dir(args.out, dd)
    return 0


if __name__ == "__main__":
    sys.exit(main())
