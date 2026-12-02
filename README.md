<div align="center">

# ✦ StarRailCore

**【StarRailHub 生态】0 号纯数据底库与三层按需分包仓**

94 角色 / 172 光锥 / 139 材料 / 64 遗器 · 55 项校验门禁 · 零前端零 EXE · 全生态唯一契约源

[![Release](https://img.shields.io/github/v/release/MingShengZouZu/StarRailCore?style=flat-square&color=e4c378&label=Release)](https://github.com/MingShengZouZu/StarRailCore/releases/latest)
[![Schema](https://img.shields.io/badge/Schema-starrail--core--v1-6ea8fe?style=flat-square)](docs/CONTRACT.md)
[![CI](https://img.shields.io/github/actions/workflow/status/MingShengZouZu/StarRailCore/release.yml?style=flat-square&label=CI)](https://github.com/MingShengZouZu/StarRailCore/actions)
[![License](https://img.shields.io/badge/License-MIT-8f9bb2?style=flat-square)](LICENSE)

[数据概览与分包](#1-数据概览与三层分包基准) · [生态全家桶](#2-starrailhub-生态全家桶导航) · [核心功能与边界](#3-核心功能与解耦边界) · [快速开始](#4-快速开始普通用户) · [开发与打包](#5-目录结构与开发测试打包)

</div>

---

## 1. 数据概览与三层分包基准

### 当前底库数据规模（`v1.4.1`）

| 维度 | 数量 | 说明 |
| :--- | ---: | :--- |
| 角色 | 94 | 含 5★/4★ 及开拓者全形态、晋阶、行迹树与配装/光锥推荐 |
| 光锥 | 172 | 含 5★/4★/3★ 晋阶材料与满级经验曲线 |
| 培养材料 | 139 | 含材料分类、来源标注与刷取秘境映射 |
| 遗器套装 | 64 | 含套装效果、主副词条权重与图标 |
| 自动校验 | 55 项 | `scripts/validate.py` 结构、经验曲线、官方目录与锚点全检通过 |

### 三层按需分包（GitHub Release 固定 7 资产）

每次发版产出 **3 个 `.zip` + 3 个同名 `.sha256` + 1 个独立 `manifest.json`**（`schema: "starrail-core-v1"`，Git 仓本身不存 77 MB+ 图片与压缩包）：

| 资产名 | 分包 ID | 受众 | 文件数 | 压缩体积 | 解压路径（相对 `<dataRoot>/data/`） |
| :--- | :--- | :--- | ---: | ---: | :--- |
| `core-meta.zip` | `core-meta` | **全生态必装**（OCR 可选） | 4 | 0.29 MB | `data.json`, `data.js`, `trace-data.js`, `srdata.js` |
| `icons-common.zip` | `icons-common` | Calc + Runner + 图鉴列表 | 1,283 | 6.05 MB | `assets/icon/{character,item,light_cone,relic,skill,property,path}/**` |
| `art-hd.zip` | `art-hd` | 仅视觉图鉴按需下载 | 533 | 70.64 MB | `assets/image/**`, `assets/bg/starfield.png` |
| `manifest.json` | — | 独立 Release 资产 | 1 | ~1 KB | 由 Toolbox 增量合并写入 `<dataRoot>/data/manifest.json`（杜绝循环哈希） |

---

## 2. StarRailHub 生态全家桶导航

```mermaid
flowchart TB
  Core["StarRailCore<br/>0 号纯数据与分层素材底库"] -->|<dataRoot>/data/| Magic["StarRailMagicData<br/>纯视觉图鉴观察前端 (:8731)"]
  Core -->|<dataRoot>/data/| Calc["StarRailCalc<br/>独立养成计算器 (:8732)"]
  Core -.->|可选| OCR["StarRailOCR<br/>背包与体力识别 (:8733)"]
  Core -->|<dataRoot>/data/| Runner["StarRailRunner<br/>刷本执行器 (:8734)"]
  Toolbox["StarRailToolbox<br/>模块管家与多标签工作台 (:8730)"] -.->|调度/更新/内嵌托管| Magic
  Toolbox -.->|调度/更新/内嵌托管| Calc
  Toolbox -.->|调度/更新/内嵌托管| OCR
  Toolbox -.->|调度/更新/内嵌托管| Runner
```

| 生态模块 | 仓库 | 职责定位 | 默认端口 |
| :--- | :--- | :--- | :--- |
| **`StarRailCore`（当前仓库）** | [MingShengZouZu/StarRailCore](https://github.com/MingShengZouZu/StarRailCore) | **0 号纯数据底库与三层按需分包、全生态契约总源** | 无 |
| `StarRailToolbox` | [MingShengZouZu/StarRailToolbox](https://github.com/MingShengZouZu/StarRailToolbox) | 可选模块管家、多源下载器与多标签内嵌工作台 | `127.0.0.1:8730` |
| `StarRailMagicData` | [MingShengZouZu/StarRailMagicData](https://github.com/MingShengZouZu/StarRailMagicData) | 纯视觉图鉴观察前端（角色 / 光锥 / 遗器 / 行迹图） | `127.0.0.1:8731` |
| `StarRailCalc` | [MingShengZouZu/StarRailCalc](https://github.com/MingShengZouZu/StarRailCalc) | 独立养成材料计算与刷取规划工作台 | `127.0.0.1:8732` |
| `StarRailOCR` | [MingShengZouZu/StarRailOCR](https://github.com/MingShengZouZu/StarRailOCR) | 零点击背包材料与开拓力 OCR 识别工具 | `127.0.0.1:8733` |
| `StarRailRunner` | [MingShengZouZu/StarRailRunner](https://github.com/MingShengZouZu/StarRailRunner) | 自动化执行器前端（驱动外部小助手刷本） | `127.0.0.1:8734` |

> 全生态统一接口契约与视觉规范见本仓库权威文档：[docs/CONTRACT.md](docs/CONTRACT.md)（v2.5.1），CSS Token 参考模板见 [docs/sr-tokens.css](docs/sr-tokens.css)。

---

## 3. 核心功能与解耦边界

- **只做什么**：上游游戏解包数据抓取、清洗聚合、图标/立绘 WebP 转码、55 项结构与官方锚点自检、三层确定性分包发布，以及全生态规范 [docs/CONTRACT.md](docs/CONTRACT.md)、跨仓规则模板 [docs/AGENTS.template.md](docs/AGENTS.template.md) 与体检脚本 [scripts/check_repo_contract.py](scripts/check_repo_contract.py) 的单点维护。
- **不做什么**：不包含任何前端页面、视图渲染脚本（如行迹图渲染 JS）、GUI/EXE 或业务计算逻辑；不包含具体应用的私有图标与截图。
- **零冲突落盘**：三个分包的目录前缀严格互斥，支持按模块 `requires` 增量按需下载与局部更新。

---

## 4. 快速开始（普通用户）

- **普通用户**：**无需手动下载本仓库**。安装并打开 [StarRailToolbox](https://github.com/MingShengZouZu/StarRailToolbox)（或任意生态模块）后，由 Toolbox 按已装模块的 `requires` 自动从 GitHub Releases 拉取、校验并增量落盘至本机 `<dataRoot>/data/`。
- **开发者本地联调**：如需直接把本地打包产物同步至本机共享数据目录（按 `STARRAIL_DATA_DIR` → `STARRAIL_HUB_HOME` → `%LOCALAPPDATA%\StarRailHub\bootstrap.json` 顺序定位）：
  ```bash
  python scripts/pack.py --install-local
  ```

---

## 5. 目录结构与开发、测试、打包

```text
StarRailCore/
├── VERSION                         # 底库版本号
├── AGENTS.md                       # 本仓开发铁律（AI 对话自动加载）
├── docs/
│   ├── CONTRACT.md                 # StarRailHub 全生态唯一权威规范（v2.5.1）
│   ├── AGENTS.template.md          # 全生态 6 仓通用规则模板
│   └── sr-tokens.css               # StarRailHub Design System v1 CSS Token 参考模板
├── data/
│   ├── raw/                        # 上游原始 JSON 快照
│   └── trace-layout.json           # 行迹树 1:1 坐标模板
├── sdk/
│   └── srdata.js                   # UMD 无依赖只读查询 SDK
├── static/
│   └── assets/bg/starfield.png
└── scripts/
    ├── build.py                    # 数据构建 + 素材拉取/转码 -> build/（gitignore）
    ├── validate.py                 # 55 项结构/曲线/官方锚点自检门禁
    ├── pack.py                     # 校验 + 三层分包 + .sha256 + manifest.json -> dist/
    ├── check_repo_contract.py      # 全生态跨仓规范体检脚本
    ├── update.py                   # 一键更新编排
    ├── fetch_official.py           # 官方目录交叉核对
    ├── fetch_relics.py             # 遗器文案同步
    └── fetch_lc_rec.py             # 推荐光锥抓取
```

常用开发命令：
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

# 4. 跨仓规范自检
python scripts/check_repo_contract.py . --is-core
```

---

## 6. 免责声明与开源协议

- 《崩坏：星穹铁道》相关的游戏名称、图标、立绘与文本素材版权均归属 **米哈游（miHoYo / HoYoverse）** 所有。本项目仅作为非商业性的开源数据整理与工具生态底座。
- 致谢上游社区数据项目：[Mar-7th/StarRailRes](https://github.com/Mar-7th/StarRailRes)、[Mar-7th/StarRailScore](https://github.com/Mar-7th/StarRailScore)、米游社养成计算器开放目录与 BWIKI。
- 本仓库脚本与文档代码基于 **[MIT License](LICENSE)** 开源。
