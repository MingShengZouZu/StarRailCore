# StarRailCore

[![Latest Release](https://img.shields.io/github/v/release/MingShengZouZu/StarRailCore?style=flat-square&color=e4c378)](https://github.com/MingShengZouZu/StarRailCore/releases/latest)
[![Schema](https://img.shields.io/badge/schema-starrail--core--v1-6ea8fe?style=flat-square)](docs/CONTRACT.md)
[![CI](https://img.shields.io/github/actions/workflow/status/MingShengZouZu/StarRailCore/release.yml?style=flat-square&label=CI)](https://github.com/MingShengZouZu/StarRailCore/actions)
[![License](https://img.shields.io/badge/license-MIT-34d399?style=flat-square)](LICENSE)

**StarRailHub 生态 0 号纯数据底库与三层按需分包仓** —— 零前端、零 GUI/EXE、55 项数据校验门禁、全生态唯一契约源（[docs/CONTRACT.md](docs/CONTRACT.md)）。

---

## 数据概览与三层分包基准

### 当前底库数据规模（`v1.4.1`）

| 维度 | 数量 | 说明 |
|---|---:|---|
| 角色 | 94 | 含 5★/4★ 及开拓者全形态、晋阶、行迹树与配装/光锥推荐 |
| 光锥 | 172 | 含 5★/4★/3★ 晋阶材料与满级经验曲线 |
| 培养材料 | 139 | 含材料分类、来源标注与刷取秘境映射 |
| 遗器套装 | 64 | 含套装效果、主副词条权重与图标 |
| 自动校验 | 55 项 | `scripts/validate.py` 结构、经验曲线、官方目录与锚点全检通过 |

### 三层按需分包（GitHub Release 固定 7 资产）

每次发版产出 **3 个 `.zip` + 3 个同名 `.sha256` + 1 个独立 `manifest.json`**（`schema: "starrail-core-v1"`，Git 仓本身不存 77 MB+ 图片与压缩包）：

| 资产名 | 分包 ID | 受众 | 文件数 | 压缩体积 | 解压路径（相对 `<dataRoot>/data/`） |
|---|---|---|---:|---:|---|
| `core-meta.zip` | `core-meta` | **全生态必装**（OCR 可选） | 4 | 0.29 MB | `data.json`, `data.js`, `trace-data.js`, `srdata.js` |
| `icons-common.zip` | `icons-common` | Calc + Runner + 图鉴列表 | 1,283 | 6.05 MB | `assets/icon/{character,item,light_cone,relic,skill,property,path}/**` |
| `art-hd.zip` | `art-hd` | 仅视觉图鉴按需下载 | 533 | 70.64 MB | `assets/image/**`, `assets/bg/starfield.png` |
| `manifest.json` | — | 独立 Release 资产 | 1 | ~1 KB | 由 Toolbox 增量合并写入 `<dataRoot>/data/manifest.json`（杜绝循环哈希） |

---

## StarRailHub 生态全家桶导航

`StarRailHub` 全生态采用**彻底单向解耦**架构：所有模块平等独立运行，通过 `%LOCALAPPDATA%\StarRailHub\bootstrap.json` 共享同一份 `<dataRoot>` 数据与存档目录，并统一遵循本仓库维护的权威规范 **[docs/CONTRACT.md](docs/CONTRACT.md)（v2.3.1）**。

| 模块 | 职责定位 | 类型 | 默认本地端口 |
|---|---|---|---|
| **[StarRailCore](https://github.com/MingShengZouZu/StarRailCore)** | **0 号纯数据与三层素材底库 / 生态契约总源（本仓库）** | `data-pack` | 无（`0`） |
| [StarRailToolbox](https://github.com/MingShengZouZu/StarRail-Toolbox) | 可选模块管家、多源测速下载器与多标签内嵌工作台 | `standalone-app` | `127.0.0.1:8730` |
| [StarRailMagicData](https://github.com/MingShengZouZu/StarRail-MagicData) | 纯视觉图鉴与数据观察前端（零内置数据/零计算） | `standalone-app` | `127.0.0.1:8731` |
| [StarRailCalc](https://github.com/MingShengZouZu/StarRail-Calc) | 独立养成计算与刷取规划工作台 | `standalone-app` | `127.0.0.1:8732` |
| [StarRailOCR](https://github.com/MingShengZouZu/StarRailOCR) | 零点击背包材料与开拓力/燃料 OCR 识别工具 | `standalone-app` | `127.0.0.1:8733` |
| StarRailRunner（即将公开） | 自动化执行器前端（驱动外部小助手刷本） | `standalone-app` | `127.0.0.1:8734` |

---

## 核心功能与边界

- **只做什么**：上游游戏解包数据抓取、清洗聚合、图标/立绘 WebP 转码、55 项结构与官方锚点自检、三层确定性分包发布，以及全生态规范 [docs/CONTRACT.md](docs/CONTRACT.md) 与 CSS Token 参考模板 [docs/sr-tokens.css](docs/sr-tokens.css) 的单点维护。
- **不做什么**：不包含任何前端页面、视图渲染脚本（如行迹图渲染 JS）、GUI/EXE 或业务计算逻辑；不包含具体应用的私有图标与截图。
- **零冲突落盘**：三个分包的目录前缀严格互斥，支持按模块 `requires` 增量按需下载与局部更新。

---

## 快速开始

- **普通用户**：**无需手动下载本仓库**。安装并打开 [StarRailToolbox](https://github.com/MingShengZouZu/StarRail-Toolbox)（或任意生态模块）后，由 Toolbox 按已装模块的 `requires` 自动从 GitHub Releases 拉取、校验并增量落盘至本机 `<dataRoot>/data/`。
- **开发者本地联调**：如需直接把本地打包产物同步至本机共享数据目录（按 `STARRAIL_DATA_DIR` → `STARRAIL_HUB_HOME` → `%LOCALAPPDATA%\StarRailHub\bootstrap.json` 顺序定位）：
  ```bash
  python scripts/pack.py --install-local
  ```

---

## 开发、校验与打包

### 仓库结构

```text
StarRailCore/
├── VERSION                    # 底库版本号
├── docs/
│   ├── CONTRACT.md            # StarRailHub 全生态唯一权威规范（v2.3.1）
│   └── sr-tokens.css          # StarRailHub Design System v1 CSS Token 参考模板
├── data/
│   ├── raw/                   # 上游原始 JSON 快照
│   └── trace-layout.json      # 行迹树 1:1 坐标模板
├── sdk/
│   └── srdata.js              # UMD 无依赖只读查询 SDK
├── static/
│   └── assets/bg/starfield.png
└── scripts/
    ├── build.py               # 数据构建 + 素材拉取/转码 -> build/（gitignore）
    ├── validate.py            # 55 项结构/曲线/官方锚点自检门禁
    ├── pack.py                # 校验 + 三层分包 + .sha256 + manifest.json -> dist/
    ├── update.py              # 一键更新编排
    ├── fetch_official.py      # 官方目录交叉核对
    ├── fetch_relics.py        # 遗器文案同步
    └── fetch_lc_rec.py        # 推荐光锥抓取
```

### 常用命令

```bash
# 安装依赖（仅图片转码需要 Pillow；离线纯数据构建与分包零外部依赖）
pip install -r requirements.txt

# 1. 在线全量构建（拉取最新数据 + 下载/转码图标与立绘 -> build/）
python scripts/build.py

# 1b. 使用 data/raw/ 快照离线重建（不联网）
python scripts/build.py --offline --no-icons

# 2. 运行 55 项数据校验门禁
python scripts/validate.py

# 3. 校验并打包三层分包 + .sha256 + manifest.json -> dist/
python scripts/pack.py
```

---

## 免责声明与开源协议

- 《崩坏：星穹铁道》相关的游戏名称、图标、立绘与文本素材版权均归属 **米哈游（HoYoverse）** 所有。本项目仅作为非商业性的开源数据整理与工具生态底座。
- 致谢上游社区数据项目：[Mar-7th/StarRailRes](https://github.com/Mar-7th/StarRailRes)、[Mar-7th/StarRailScore](https://github.com/Mar-7th/StarRailScore)、米游社养成计算器开放目录与 BWIKI。
- 本仓库脚本与文档代码基于 **[MIT License](LICENSE)** 开源。
