#!/usr/bin/env python3
"""StarRailHub 跨仓规范体检脚本（对齐 docs/CONTRACT.md v2.5.4）。

用法：
    python scripts/check_repo_contract.py <目标仓库路径> [--is-core] [--strict]

说明：
    - 零外部依赖（仅使用 Python 标准库），可在任意 StarRailHub 仓库发版前一键运行。
    - 检查项覆盖：README 门面规范（§9）、module.json 注册表契约（§6）、隐私防泄露、
      桌面仓截图体积与引用、以及前端改动未同步截图/README 的发版提醒。
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

ECOSYSTEM_MODULES = [
    "StarRailCore",
    "StarRailToolbox",
    "StarRailMagicData",
    "StarRailCalc",
    "StarRailOCR",
    "StarRailRunner",
]

EXPECTED_PORTS = {
    "toolbox": 8730,
    "magicdata": 8731,
    "calc": 8732,
    "ocr": 8733,
    "runner": 8734,
}

EXPECTED_EXES = {
    "toolbox": "StarRailToolbox.exe",
    "magicdata": "StarRailMagicData.exe",
    "calc": "StarRailCalc.exe",
    "ocr": "StarRailOCR.exe",
    "runner": "StarRailRunner.exe",
}

SCREENSHOT_EXTS = {".webp", ".png", ".jpg", ".jpeg"}
FRONTEND_EXTS = {".html", ".htm", ".css", ".js", ".mjs", ".ts", ".tsx", ".vue", ".svelte"}
MAX_SCREENSHOT_KB = 500
ROOT_FILE_WHITELIST = {
    ".gitignore",
    ".gitattributes",
    ".editorconfig",
    "LICENSE",
    "README.md",
    "VERSION",
    "module.json",
    "pyproject.toml",
    "requirements.txt",
}
MODULE_REQUIRED_KEYS = [
    "id",
    "name",
    "version",
    "type",
    "description",
    "repo",
    "port",
    "exe",
    "icon",
    "requires",
    "optional",
    "supportsEmbed",
]
DESKTOP_GITIGNORE_TOKENS = ["AGENTS.md", "*.exe", "_internal", "build", "dist", "__pycache__"]


class Reporter:
    def __init__(self) -> None:
        self.passes: List[str] = []
        self.warns: List[str] = []
        self.fails: List[str] = []

    def ok(self, msg: str) -> None:
        self.passes.append(msg)
        print(f"[PASS] {msg}")

    def warn(self, msg: str) -> None:
        self.warns.append(msg)
        print(f"[WARN] {msg}")

    def fail(self, msg: str) -> None:
        self.fails.append(msg)
        print(f"[FAIL] {msg}")


def check_readme(repo: Path, is_core: bool, rep: Reporter) -> None:
    readme_path = repo / "README.md"
    if not readme_path.is_file():
        rep.fail("缺少 README.md")
        return

    text = readme_path.read_text(encoding="utf-8", errors="replace")
    if len(text.strip()) < 100:
        rep.fail("README.md 内容过短，不符合 §9.3 标准 7 段结构")
        return
    rep.ok("存在 README.md")

    # 1. CONTRACT.md 外链检查
    if "CONTRACT.md" in text:
        rep.ok("README.md 已包含 CONTRACT.md 规范链接")
    else:
        rep.fail("README.md 缺少指向 StarRailCore/docs/CONTRACT.md 的规范链接（§9.3 第 3 段）")

    # 2. 生态互联表 6 模块齐备性检查
    missing_mods = [m for m in ECOSYSTEM_MODULES if m not in text]
    if not missing_mods:
        rep.ok("README.md 生态互联表包含全部 6 个无连字符标准模块名")
    else:
        rep.fail(f"README.md 生态互联表缺少模块：{', '.join(missing_mods)}")

    # 3. 禁止已淘汰旧名
    legacy_hits: List[str] = []
    if re.search(r"\bStarRailData\b", text):
        legacy_hits.append("StarRailData")
    if re.search(r"\bStarRail-DataHub\b", text):
        legacy_hits.append("StarRail-DataHub")
    if legacy_hits:
        rep.fail(f"README.md 包含已淘汰旧名：{', '.join(legacy_hits)}（§0 / §9.1）")
    else:
        rep.ok("README.md 未发现已淘汰旧名")

    # 4. 隐私泄露检测（本机路径 / 私网代理）
    privacy_patterns: List[Tuple[str, str]] = [
        (r"[A-Za-z]:\\Users\\[^\\\s`\"')]+", "Windows 个人用户目录路径"),
        (r"/Users/[^/\s`\"')]+", "macOS 个人用户目录路径"),
        (r"ghfast\.top", "私网/个人代理域名 ghfast.top"),
        (r"\b192\.168\.\d+\.\d+\b", "局域网私网 IP"),
    ]
    leaks = []
    for pat, label in privacy_patterns:
        if re.search(pat, text):
            leaks.append(label)
    if leaks:
        rep.fail(f"README.md 疑似存在隐私泄露：{', '.join(leaks)}（§9.1 第 3 条）")
    else:
        rep.ok("README.md 隐私路径/代理检查通过")

    # 5. 居中 Hero 风格与 shields.io Badges 统一检查
    has_center = '<div align="center">' in text
    has_hero_title = bool(re.search(r"^(#\s+.*StarRail|<h1[^>]*>.*StarRail)", text, re.M))
    if has_center and has_hero_title:
        rep.ok("README.md 顶部符合居中 Hero 统一风格")
    else:
        rep.warn("README.md 顶部缺少居中 Hero（<div align=\"center\">）或模块主标题（§9.3）")

    badge_urls = re.findall(r"https://img\.shields\.io/[^\s)\"']+", text)
    if not badge_urls:
        rep.warn("README.md 未检测到 shields.io Badges（§9.3 第 1 段建议配置）")
    else:
        bad_badges = [u for u in badge_urls if "style=flat-square" not in u]
        if bad_badges:
            rep.warn(
                f"检测到 {len(bad_badges)} 个徽章未使用 style=flat-square（§9.3 第 1 段要求统一风格）"
            )
        else:
            rep.ok(f"全部 {len(badge_urls)} 个 Badges 均符合 style=flat-square 规范")

    # 5b. CI 徽章指向的 workflow 文件真实性检查
    wf_refs = re.findall(r"workflow/status/[^/]+/[^/]+/([^?)\s]+)", text)
    if wf_refs:
        missing_wf = [w for w in wf_refs if not (repo / ".github" / "workflows" / w).is_file()]
        if missing_wf:
            rep.fail(f"README.md CI 徽章指向不存在的 workflow：{', '.join(missing_wf)}（§7.3）")
        else:
            rep.ok(f"README.md CI 徽章 workflow 文件真实存在：{', '.join(wf_refs)}")

    # 6. 桌面应用仓截图检查
    if not is_core:
        shot_dir = repo / "docs" / "screenshots"
        if not shot_dir.is_dir():
            rep.warn("桌面应用仓缺少 docs/screenshots/ 目录（§9.3 第 2 段）")
        else:
            shots = [
                p for p in shot_dir.iterdir()
                if p.is_file() and p.suffix.lower() in SCREENSHOT_EXTS
            ]
            if not shots:
                rep.warn("docs/screenshots/ 目录内无有效截图文件（.webp/.png/.jpg）")
            else:
                oversized = [
                    f"{p.name} ({p.stat().st_size / 1024:.0f} KB)"
                    for p in shots
                    if p.stat().st_size > MAX_SCREENSHOT_KB * 1024
                ]
                if oversized:
                    rep.warn(
                        f"以下截图超过 {MAX_SCREENSHOT_KB} KB 建议上限：{', '.join(oversized)}"
                    )
                else:
                    rep.ok(f"docs/screenshots/ 共 {len(shots)} 张截图，体积均 ≤ {MAX_SCREENSHOT_KB} KB")

        if "docs/screenshots/" in text:
            rep.ok("README.md 已引用 docs/screenshots/ 视觉预览图")
        else:
            rep.warn("README.md 未引用 docs/screenshots/ 截图（§9.3 第 2 段）")


def check_module_json(repo: Path, is_core: bool, rep: Reporter) -> None:
    mod_path = repo / "module.json"
    if not mod_path.is_file():
        if is_core:
            rep.ok("纯数据仓无 module.json（符合 §1 / §6）")
        else:
            rep.warn("未在仓库根目录找到 module.json（若为桌面应用仓，请按 §6 补充）")
        return

    try:
        data = json.loads(mod_path.read_text(encoding="utf-8"))
    except Exception as exc:
        rep.fail(f"module.json 解析失败：{exc}")
        return

    if not isinstance(data, dict):
        rep.fail("module.json 根节点必须为 JSON 对象")
        return
    rep.ok("module.json JSON 格式合法")

    if "dataPacks" in data:
        rep.fail("module.json 使用了已废止字段 dataPacks，请改用 requires / optional（§6）")
    else:
        rep.ok("module.json 未使用废止字段 dataPacks")

    mod_id = data.get("id")
    if isinstance(mod_id, str) and mod_id in EXPECTED_PORTS:
        port = data.get("port")
        if port == EXPECTED_PORTS[mod_id]:
            rep.ok(f"module.json 端口对齐：{mod_id} -> {port}")
        else:
            rep.fail(
                f"module.json 端口漂移：{mod_id} 期望 {EXPECTED_PORTS[mod_id]}，实际 {port}"
            )

        exe = data.get("exe")
        if exe == EXPECTED_EXES[mod_id]:
            rep.ok(f"module.json exe 命名对齐：{exe}")
        elif exe:
            rep.warn(
                f"module.json exe 为 {exe}，建议统一为无连字符标准名 {EXPECTED_EXES[mod_id]}"
            )
        else:
            rep.fail(f"module.json 缺少 exe 字段（期望 {EXPECTED_EXES[mod_id]}）")

    icon_rel = data.get("icon")
    if isinstance(icon_rel, str) and icon_rel.strip():
        if (repo / icon_rel).is_file():
            rep.ok(f"module.json icon 文件存在：{icon_rel}")
        else:
            rep.fail(f"module.json 声明的 icon 文件不存在：{icon_rel}")

    # 必填基础键检查（Toolbox 自身可省略 supportsEmbed）
    req_keys = [
        k for k in MODULE_REQUIRED_KEYS
        if not (mod_id == "toolbox" and k == "supportsEmbed")
    ]
    missing_keys = [k for k in req_keys if k not in data]
    if missing_keys:
        rep.warn(f"module.json 缺少推荐基础必填键：{', '.join(missing_keys)}（§6.1）")
    else:
        rep.ok("module.json 基础必填键完整（§6.1）")

    # 版本号一致性检查（module.json vs VERSION / pyproject.toml）
    mod_ver = str(data.get("version", "")).strip()
    if mod_ver:
        mismatches = []
        ver_file = repo / "VERSION"
        if ver_file.is_file():
            v_txt = ver_file.read_text(encoding="utf-8", errors="replace").strip()
            if v_txt != mod_ver:
                mismatches.append(f"VERSION={v_txt}")
        pyproj = repo / "pyproject.toml"
        if pyproj.is_file():
            m = re.search(
                r'version\s*=\s*"([^"]+)"',
                pyproj.read_text(encoding="utf-8", errors="replace"),
            )
            if m and m.group(1) != mod_ver:
                mismatches.append(f"pyproject.toml={m.group(1)}")
        if mismatches:
            rep.fail(
                f"版本号漂移：module.json={mod_ver} 与 {', '.join(mismatches)} 不一致（§6.1）"
            )
        else:
            rep.ok(f"版本号单点一致：{mod_ver}")


def check_governance_files(repo: Path, is_core: bool, rep: Reporter) -> None:
    """检查单点规范维护（CONTRACT.md 只留 Core）与 AGENTS.md 不误传远端。"""
    if (repo / ".git").exists():
        try:
            proc = subprocess.run(
                ["git", "-C", str(repo), "ls-files", "AGENTS.md"],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                rep.fail("AGENTS.md 不应提交至远程仓库（请执行 git rm --cached AGENTS.md 并写入 .gitignore，§7.3）")
            else:
                rep.ok("AGENTS.md 未提交至远程仓库（符合 §7.3）")
        except OSError:
            pass

    if not is_core:
        copies = [
            str(p.relative_to(repo))
            for p in repo.rglob("CONTRACT.md")
            if ".git" not in p.parts and "node_modules" not in p.parts and ".venv" not in p.parts
        ]
        if copies:
            rep.fail(
                f"下游仓库不应保留本地 CONTRACT.md 副本（应只留在 StarRailCore）：{', '.join(copies)}"
            )
        else:
            rep.ok("无本地 CONTRACT.md 副本（符合规范单点维护铁律）")


def check_root_cleanliness(repo: Path, rep: Reporter) -> None:
    """检查 Git 仓库根目录清洁度（§7.3）：仅保留白名单元信息/配置文件，禁止提交构建产物。"""
    if not (repo / ".git").exists():
        return
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), "ls-files"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return
    except OSError:
        return

    root_tracked = sorted(
        f for f in proc.stdout.splitlines() if f and "/" not in f and "\\" not in f
    )
    bad_artifacts = [
        f for f in root_tracked
        if f.lower().endswith((".exe", ".exe.config", ".log", ".zip", ".sha256"))
    ]
    non_whitelist = [
        f for f in root_tracked
        if f not in ROOT_FILE_WHITELIST and f not in bad_artifacts
    ]

    if bad_artifacts:
        rep.fail(
            f"根目录存在不应提交进 Git 的运行/构建产物：{', '.join(bad_artifacts)}（§7.3）"
        )
    if non_whitelist:
        rep.fail(
            f"根目录存在非白名单散落文件（应归入子目录）：{', '.join(non_whitelist)}（§7.3）"
        )
    if not bad_artifacts and not non_whitelist:
        rep.ok("仓库根目录清洁，全部已跟踪文件均符合 §7.3 白名单")


def check_gitignore_baseline(repo: Path, is_core: bool, rep: Reporter) -> None:
    """检查桌面应用仓 .gitignore 公共基线（§7.3）。"""
    gi_path = repo / ".gitignore"
    if not gi_path.is_file():
        rep.fail("缺少 .gitignore 文件")
        return
    if is_core:
        return
    gi_txt = gi_path.read_text(encoding="utf-8", errors="replace")
    missing = [tok for tok in DESKTOP_GITIGNORE_TOKENS if tok not in gi_txt]
    if missing:
        rep.warn(f".gitignore 缺少桌面仓公共基线条目：{', '.join(missing)}（§7.3）")
    else:
        rep.ok(".gitignore 覆盖全部桌面仓公共基线（§7.3）")


def check_ui_sync_reminder(repo: Path, is_core: bool, rep: Reporter) -> None:
    if is_core or not (repo / ".git").exists():
        return

    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), "status", "--porcelain"],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            return
        changed = [line[3:].strip() for line in proc.stdout.splitlines() if len(line) > 3]
    except OSError:
        return

    if not changed:
        return

    ui_changed = [p for p in changed if Path(p).suffix.lower() in FRONTEND_EXTS]
    docs_updated = any(
        p.startswith("docs/screenshots/") or p == "README.md" for p in changed
    )
    if ui_changed and not docs_updated:
        rep.warn(
            f"工作区检测到 {len(ui_changed)} 个前端文件改动但未同步 docs/screenshots/ 或 README.md；"
            "若属于界面大改，发版前请务必更新截图与说明（§9.3 / §9.4）"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="StarRailHub 跨仓规范体检脚本")
    parser.add_argument("repo", nargs="?", default=".", help="目标仓库路径（默认当前目录）")
    parser.add_argument("--is-core", action="store_true", help="按 0 号纯数据仓 StarRailCore 口径检查")
    parser.add_argument("--strict", action="store_true", help="将 WARN 也视为非零退出码")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"[FAIL] 目录不存在：{repo}", file=sys.stderr)
        return 2

    is_core = args.is_core or repo.name == "StarRailCore"
    print(f"=== StarRailHub 规范体检：{repo.name} ({'Core 纯数据仓' if is_core else '桌面应用仓'}) ===")

    rep = Reporter()
    check_governance_files(repo, is_core, rep)
    check_root_cleanliness(repo, rep)
    check_gitignore_baseline(repo, is_core, rep)
    check_readme(repo, is_core, rep)
    check_module_json(repo, is_core, rep)
    check_ui_sync_reminder(repo, is_core, rep)

    print(
        f"=== 汇总：{len(rep.passes)} PASS / {len(rep.warns)} WARN / {len(rep.fails)} FAIL ==="
    )
    if rep.fails:
        return 1
    if args.strict and rep.warns:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
