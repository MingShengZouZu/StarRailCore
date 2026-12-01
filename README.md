# StarRailCore

`MingShengZouZu/StarRailCore` 是 StarRail 生态的 **0 号纯数据底库仓库**（纯数据与分包素材生产/分发仓，不含前端、GUI 或 EXE）。

上游表现层工具（如 `StarRail-MagicData` 视觉图鉴、养成计算器、OCR 等）均通过 `StarRail-Toolbox` 或本地路径定位，共同读取本机统一的 `<dataRoot>/data/` 数据目录。

> 完整生态对接约束见 **[docs/CONTRACT.md](docs/CONTRACT.md)**。

## 三层按需分包（GitHub Release 附件）

每次发布均附带同名 `.sha256` 校验文件及独立顶层 `manifest.json`（`schema: "starrail-core-v1"`）：

| 资产 | 受众 | 解压目标（相对 `<dataRoot>/data/`） | 说明 |
|---|---|---|---|
| `core-meta.zip` | 全生态必装 | `data.json`, `data.js`, `trace-data.js`, `srdata.js` | 全量角色/光锥/遗器/材料/行迹树与 UMD 只读查询 SDK |
| `icons-common.zip` | Calc + OCR + 图鉴列表 | `assets/icon/**` | 128×128 通用图标 PNG（角色、材料、光锥、遗器、技能、属性、命途） |
| `art-hd.zip` | MagicData 视觉图鉴按需 | `assets/image/**`, `assets/bg/**` | 高清立绘/半身像/光锥卡面 WebP 及星空背景 |
| `manifest.json` | 独立 Release 资产 | `manifest.json` | 版本号、游戏版本、更新时间与三包 `sha256` / `size`（独立发布避免循环哈希） |

## 仓库结构（方案 A）

Git 仓库仅保存构建脚本、原始数据快照与静态兜底资源；77 MB+ 图片素材与压缩包产物仅在构建/发版阶段落入被 `.gitignore` 忽略的 `build/` 与 `dist/`，通过 **GitHub Releases** 分发。

```text
StarRailCore/
├── VERSION                    # 底库版本号
├── data/
│   ├── raw/                   # 上游原始 JSON 快照
│   └── trace-layout.json      # 行迹树 1:1 坐标模板
├── sdk/
│   └── srdata.js              # UMD 通用只读查询 SDK
├── static/
│   └── assets/bg/starfield.png
└── scripts/
    ├── build.py               # 数据构建 + 素材拉取/转码 -> build/
    ├── validate.py            # 结构/曲线/外部锚点自检
    ├── pack.py                # 三层分包 + .sha256 + manifest.json -> dist/
    ├── update.py              # 一键更新编排
    ├── fetch_official.py      # 官方目录交叉核对
    ├── fetch_relics.py        # 遗器文案同步
    └── fetch_lc_rec.py        # 推荐光锥抓取
```

## 常用命令

```bash
# 1. 安装依赖（仅图片转码需要 Pillow；离线纯数据构建零外部依赖）
pip install -r requirements.txt

# 2. 全量在线构建（拉取最新数据 + 下载/转码图标与立绘 -> build/）
python scripts/build.py

# 2b. 仅使用 data/raw/ 本地快照离线重建（跳过网络）
python scripts/build.py --offline --no-icons

# 3. 运行数据自检
python scripts/validate.py

# 4. 校验并打包三层分包 + manifest.json -> dist/
python scripts/pack.py

# 4b. 打包并同步解压安装至本机 <dataRoot>/data/（供 MagicData/Calc 联调）
python scripts/pack.py --install-local
```

## 本机统一落盘路径定位优先级

1. 环境变量 `STARRAIL_DATA_DIR`（直接指向 `<dataDir>`）
2. 环境变量 `STARRAIL_HUB_HOME` → `<STARRAIL_HUB_HOME>/data`
3. `%LOCALAPPDATA%\StarRailHub\bootstrap.json` → `<dataRoot>/data`
