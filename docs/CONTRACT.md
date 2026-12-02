# StarRailHub 生态架构与 StarRailCore 数据对接规范（v2.5.4）

> 本文档是 `StarRailHub` 全生态（`StarRailCore`、`StarRailToolbox`、`StarRailMagicData`、`StarRailCalc`、`StarRailOCR`、`StarRailRunner` 及未来任意独立模块）的**统一架构与接口契约**，合并了生态模块化治理、共享数据目录、**0 号纯数据底库 `StarRailCore` 三层分包协议**、轻 Hub 协议、安全基线、**Toolbox 多标签内嵌宿主协议**、发版规范、**统一视觉设计语言（StarRailHub Design System v1）**与**GitHub 仓库主页展示规范**。
>
> **单点维护铁律（规范只留在 `StarRailCore`，杜绝多仓漂移）**：本规范**仅存放并维护于 `MingShengZouZu/StarRailCore/docs/CONTRACT.md`**。所有跨模块契约变更均须先在此落盘并递增版本号；**其余下游应用仓库严禁保留本地 `docs/CONTRACT.md` 副本**，一律在 `README.md` 中直接链接线上地址，本地开发时通过根目录 `AGENTS.md` 自动指引查阅兄弟路径 `../StarRailCore/docs/CONTRACT.md`。

---

## 0. 命名总表（全生态统一无连字符 PascalCase）

全生态所有正式仓库名、默认安装目录名（`dirName`）与打包 EXE 名统一采用**无连字符 PascalCase**，彻底消除连字符混用：

| 名称 | 真正含义 | 实际出现位置 | 历史别名兼容（仅 `aliases` 过渡） |
|---|---|---|---|
| **`StarRailHub`** | **整个生态的总品牌名**（不是某个独立 EXE） | `%LOCALAPPDATA%\StarRailHub\bootstrap.json`、`STARRAIL_HUB_HOME`、生态文档 | — |
| **`<dataRoot>`**（默认建议名 `StarRailHubData`） | **用户自选的本机共享总目录**（含 `data/`、`user/`、`cache/`、`logs/`、`apps/`） | `bootstrap.json` 中的 `dataRoot` 字段（如 `D:\StarRailHubData`） | 代码中一律读取 `<dataRoot>`，绝不硬编码目录名 |
| **`StarRailCore`** | **0 号纯数据底库**（纯数据与分包素材仓，无前端/EXE） | 仓库 `MingShengZouZu/StarRailCore`、Release 三层包、`schema: "starrail-core-v1"`，落盘至 `<dataRoot>/data/` | 取代旧规划名 `StarRail-DataHub` |
| **`StarRailToolbox`** | **可选模块管家与多标签工作台** | 仓库 `MingShengZouZu/StarRailToolbox`、`id: "toolbox"`、`StarRailToolbox.exe` | `StarRail-Toolbox`、`StarRail-ToolBox` |
| **`StarRailMagicData`** | **纯视觉图鉴观察前端**（零内置数据/零计算） | 仓库 `MingShengZouZu/StarRailMagicData`、`id: "magicdata"`、`StarRailMagicData.exe` | `StarRail-MagicData`、`StarRail MagicData`、旧包前缀 `StarRailData` |
| **`StarRailCalc`** | **独立养成计算与刷取规划工作台** | 仓库 `MingShengZouZu/StarRailCalc`、`id: "calc"`、`StarRailCalc.exe` | `StarRail-Calc` |
| **`StarRailOCR`** | **独立背包材料与开拓力 OCR 工具** | 仓库 `MingShengZouZu/StarRailOCR`、`id: "ocr"`、`StarRailOCR.exe` | `StarRail-OCR` |
| **`StarRailRunner`** | **独立自动化执行器前端**（驱动外部小助手刷本） | 仓库 `MingShengZouZu/StarRailRunner`、`id: "runner"`、`StarRailRunner.exe` | `StarRail-Runner` |
| **`StarRailData` / `starrail_data`** | **历史旧名**（拆分前 MagicData 旧包前缀与内部 `hub.py` 目录） | 仅兼容老版本过渡 | **禁止用于新模块/新接口/新文档** |

> **一句话记忆**：品牌叫 **`StarRailHub`**，用户共享根目录叫 **`<dataRoot>`**，所有 6 个生态仓库统一无连字符 PascalCase（`StarRailCore`、`StarRailToolbox`、`StarRailMagicData`、`StarRailCalc`、`StarRailOCR`、`StarRailRunner`）。

---

## 1. 生态定位与职责边界（彻底单向解耦）

```text
                    ┌──────────────────────────────────────────┐
                    │             StarRailToolbox              │  ← 可选模块管家与多标签工作台（:8730）
                    │  注册表 / 商店 / 装卸 / 更新 / 多标签托管  │    调度应用与 StarRailCore 三层分包
                    └─────┬──────────┬──────────┬──────────┬───┘
                          │          │          │          │ 管理/托管
                          ▼          ▼          ▼          ▼
             ┌────────────────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐
             │StarRailMagicData│ │  Calc   │ │   OCR   │ │  Runner  │ ← 平等的独立应用
             │  视觉图鉴观察   │ │养成计算 │ │背包/体力│ │ 刷本执行 │   (:8731/:8732/:8733/:8734)
             └───────┬────────┘ └────┬────┘ └────┬────┘ └────┬─────┘
                     │ 只读 data/ + 读写 user/（inventory / farm_plan）
                     └───────────────┴───────────┴───────────┘
                                     ▼
            ┌─────────────────────────────────────────────────┐
            │        <用户自选 dataRoot>（本机共享目录）         │
            │  bootstrap.json 指针 + 轻 Hub 协议（无 Core.exe） │
            │   ├── data/   ← 由 StarRailCore 三层分包落盘      │
            │   ├── user/   ← 跨模块共享存档（库存/计划/设置）   │
            │   └── cache/ logs/ services.json apps/          │
            └────────────────────────▲────────────────────────┘
                                     │ GitHub Releases（三层按需分包）
            ┌────────────────────────┴────────────────────────┐
            │     MingShengZouZu/StarRailCore（0 号纯数据底库）  │
            │  上游抓取 → 清洗构建 → 55 项校验 → 三层分包发布    │
            │    （无前端 / 无视图渲染脚本 / 无 EXE / 无计算）   │
            └─────────────────────────────────────────────────┘
```

### 核心原则
1. **0 号纯数据底库独立（`StarRailCore`）**：`MingShengZouZu/StarRailCore` 是全生态唯一的游戏数据与素材生产/分发源头，**不含任何前端界面、视图渲染 JS/CSS（如行迹图渲染脚本 `trace.js`）、GUI、EXE 或业务计算逻辑**；通过 GitHub Releases 发布三层按需分包与独立 `manifest.json`（Git 仓本身不存 77 MB+ 大图与压缩包）。
2. **视图与业务彻底下沉至各应用**：
   - **视图渲染代码与样式由各桌面应用各自内置**，以保障单模块 100% 独立运行；跨仓仅共享 `StarRailCore` 纯数据协议与文档参考 Token。
   - `StarRailMagicData` 专注视觉图鉴与数据观察；`StarRailCalc` 专注养成计算与刷取规划；`StarRailOCR` 专注背包与体力识别；`StarRailRunner` 专注外部执行器调度。
3. **无强制中心宿主**：所有桌面应用都是平等的独立应用，用户只安装其中任意 1 个模块也必须能 **100% 独立运行**。
4. **Toolbox 统一治理与可选工作台**：声明式注册表、国内多源测速下载、本地 ZIP 导入、`.git` 开发仓防误删保护、三层底库分包按需调度，以及**独立子进程隔离的多标签页内嵌托管**，全部归属 `StarRailToolbox`。
5. **轻 Hub 协议层（无 `Core.exe`）**：不需要用户安装额外常驻底座程序；路径定位、存档原子读写与服务发现由各模块内置的轻量 `hub` 协议代码（~9 KB 级别，跨语言按同一 JSON Schema 实现）完成。

### 全生态标准端口与角色分配

| 模块 ID | 仓库名 / `dirName` | 角色 | 类型 | 默认本地端口 |
|---|---|---|---|---|
| `toolbox` | `MingShengZouZu/StarRailToolbox` | 统一模块管家 / 多源下载器 / 多标签工作台 | `standalone-app` | `127.0.0.1:8730` |
| `core` | `MingShengZouZu/StarRailCore` | 0 号纯数据与分层素材底库 / 契约总源 | `data-pack` | 无（`0`） |
| `magicdata` | `MingShengZouZu/StarRailMagicData` | 纯视觉图鉴观察前端 | `standalone-app` | `127.0.0.1:8731` |
| `calc` | `MingShengZouZu/StarRailCalc` | 独立养成计算与刷取规划工作台 | `standalone-app` | `127.0.0.1:8732` |
| `ocr` | `MingShengZouZu/StarRailOCR` | 零点击背包材料与开拓力 OCR 识别工具 | `standalone-app` | `127.0.0.1:8733` |
| `runner` | `MingShengZouZu/StarRailRunner` | 自动化执行器前端（驱动外部小助手刷本） | `standalone-app` | `127.0.0.1:8734` |

---

## 2. 统一数据与缓存目录规范

### 2.1 C 盘“门牌号”指针与定位优先级
所有模块启动时，按以下固定优先级定位生态总目录 `<dataRoot>` 与底库数据目录 `<dataDir>`：

1. **环境变量 `STARRAIL_DATA_DIR`**（仅覆盖底库数据目录 `<dataDir>`，最高优先级，便于开发/测试指定底库）
2. **环境变量 `STARRAIL_HUB_HOME`**（覆盖生态总目录 `<dataRoot>`，此时 `<dataDir> = <STARRAIL_HUB_HOME>/data`）
3. **门牌号指针文件**：`%LOCALAPPDATA%\StarRailHub\bootstrap.json`
   ```json
   {
     "schema": "starrail-hub-bootstrap-v1",
     "dataRoot": "D:\\StarRailHubData"
   }
   ```
   此时 `<dataDir> = <dataRoot>/data`。
4. **首次引导（全局只弹一次）**：若未配置 `bootstrap.json`，由首个启动的模块弹出目录选择引导（默认建议非 C 盘目录），确认后写入 `bootstrap.json`；后续安装或启动其他任何模块均静默读取，不再重复询问。

> **设计收益**：无论各模块解压在哪个盘符，所有工具仅凭 ~100 字节的 `bootstrap.json` 即可零配置共享同一份底库与存档；C 盘仅留 `bootstrap.json` 与必要时的 `pythonnet_rt`（~500 KB），99.9% 体积落在用户自选盘。

### 2.2 `<dataRoot>` 内部标准目录树
```text
<dataRoot>/                          # 例如 D:\StarRailHubData
├── data/                            # 共享只读底库（由 StarRailCore 三层分包落盘）
│   ├── manifest.json                # 本机已安装分包清单（Toolbox 增量合并原子写入）
│   ├── data.json                    # [core-meta] 全量角色/光锥/材料/遗器/配装/曲线
│   ├── data.js                      # [core-meta] window.SR_DATA = {...};
│   ├── trace-data.js                # [core-meta] window.SR_TRACE = {...};
│   ├── srdata.js                    # [core-meta] UMD 无依赖只读查询 SDK
│   └── assets/
│       ├── icon/                    # [icons-common] 128×128 通用图标 PNG（含 path 64/512px）
│       ├── image/                   # [art-hd] 高清立绘/半身像/光锥卡面 WebP
│       └── bg/                      # [art-hd] starfield.png
├── user/                            # 共享用户动态存档（独立于任何应用，卸载重装不丢）
│   ├── inventory.json               # 背包材料库存 + 开拓力/燃料/星琼（Calc / OCR 共享）
│   ├── farm_plan.json               # 跨模块刷取计划清单（Calc 产出 → Runner 消费）
│   ├── owned.json                   # 已拥有角色与练度配置
│   └── settings.json                # 生态级偏好设置
├── cache/                           # 各模块独立运行缓存与本地 UI 偏好（互不锁文件）
│   ├── toolbox/
│   ├── magicdata/
│   ├── calc/
│   ├── ocr/
│   └── runner/
├── logs/                            # 统一运行与崩溃日志
│   ├── toolbox.log
│   ├── magicdata.log
│   ├── calc.log
│   ├── ocr.log
│   └── runner.log
├── services.json                    # 运行时服务发现表（活跃模块 URL/PID/版本）
└── apps/                            # （可选）Toolbox 默认模块安装根目录
    └── <dirName>/
```

---

## 3. `StarRailCore` 三层按需分包与校验协议

### 3.1 Release 资产清单（`MingShengZouZu/StarRailCore`）
每次发布 GitHub Release（Tag `v<version>`）固定产出 **7 个资产**（3 个 `.zip` + 3 个同名 `.sha256` + 1 个独立 `manifest.json`）：

| 资产名 | 分包 ID | 受众 | 包内相对路径（直接解压至 `<dataRoot>/data/`） | 体积参考 |
|---|---|---|---|---:|
| `core-meta.zip` | `core-meta` | **全生态必装**（OCR 可选） | `data.json`, `data.js`, `trace-data.js`, `srdata.js` | ~0.3 MB |
| `icons-common.zip` | `icons-common` | Calc + Runner + 图鉴列表 | `assets/icon/{character,item,light_cone,relic,skill,property,path}/**` | ~6.1 MB |
| `art-hd.zip` | `art-hd` | 仅视觉图鉴按需下载 | `assets/image/{character_portrait,character_preview,light_cone_portrait,light_cone_preview}/**`, `assets/bg/starfield.png` | ~70.6 MB |
| `manifest.json` | — | 独立 Release 资产 | 供 Toolbox 校验后**按已装分包增量合并**写入 `<dataRoot>/data/manifest.json` | ~1 KB |

> **关键约束**：
> - 三个分包的目录前缀严格互斥，任意顺序解压或单层升级都不会互相覆盖。
> - `manifest.json` **不打入 `core-meta.zip`**，从根源避免哈希循环依赖。
> - `StarRailCore` 不包含任何视图渲染脚本（如 `trace.js`）、前端 CSS 或应用私有资源（如 `app.ico`、截图）。

### 3.2 `manifest.json` 格式（`schema: "starrail-core-v1"`）
```json
{
  "schema": "starrail-core-v1",
  "version": "1.4.1",
  "gameVersion": "2026-12-01 23:43:16",
  "updatedAt": "2026-12-01T15:43:40Z",
  "packs": {
    "core-meta":    { "version": "1.4.1", "asset": "core-meta.zip",    "sha256": "<64-hex>", "size": 299232 },
    "icons-common": { "version": "1.4.1", "asset": "icons-common.zip", "sha256": "<64-hex>", "size": 6340052 },
    "art-hd":       { "version": "1.4.1", "asset": "art-hd.zip",       "sha256": "<64-hex>", "size": 74069767 }
  }
}
```
同名 `.sha256` 文件遵循 GNU `sha256sum` 格式：`<64位小写hex>  <文件名>\n`。

### 3.3 Toolbox 安装与增量更新标准流程（防部分分包误判）
1. 从 `MingShengZouZu/StarRailCore` 最新 Release 下载远端 `manifest.json` 至临时路径（**严禁直接覆盖本地**）。
2. 取当前已安装（或即将安装）模块的 `requires` 并集（以及用户勾选的可选包），得到本次目标分包集合。
3. 比对本地 `<dataRoot>/data/manifest.json` 与磁盘实际目录：仅对**本地 `packs` 中不存在**、**目标目录为空**或 **`sha256` 变更**的分包执行下载。
4. 下载完成后逐包校验 `size` 与 `sha256`；不匹配立即丢弃并报错。
5. 将校验通过的 `.zip` 解压至 `<dataRoot>/data/`。
6. **增量合并写入本地 `manifest.json`（强制）**：读取原有本地 `manifest.json`（若无则新建），更新顶层 `schema` / `version` / `gameVersion` / `updatedAt`，但 **`packs` 仅合并写入本机实际已校验并解压落盘的分包条目**，未下载的分包**绝不得**写入本地 `packs`（避免先装 Calc 后装 MagicData 时误判 `art-hd` 已存在而跳过下载）；最后通过「临时文件 + `os.replace`」原子写入 `<dataRoot>/data/manifest.json`。

### 3.4 数据文件消费格式速查
| 文件 | 导出格式 | 适用场景 |
|---|---|---|
| `data.json` | UTF-8 JSON | Python / Node / Rust / HTTP 服务直接读取 |
| `data.js` | `window.SR_DATA = {...};` | 浏览器 `<script>` 直接挂载 |
| `trace-data.js` | `window.SR_TRACE = {...};` | 浏览器动态 `<script>` 懒加载行迹树纯数据 |
| `srdata.js` | UMD（无外部依赖） | 浏览器 `window.SRData` / Node `module.exports` / AMD 只读查询 |

---

## 4. 轻 Hub 共享协议、安全基线与性能约定

### 4.1 必须实现的 4 项基础能力
所有应用内置轻量 Hub 协议（严禁塞入 OCR 引擎、UI 框架或游戏数据副本），统一实现以下 4 项能力：

1. **目录定位与分包状态检测**：按第 2.1 节解析 `<dataRoot>` 与 `<dataDir>`，检查本地 `manifest.json` 的 `packs` **并核验对应磁盘目录非空**。
2. **底库读取与降级链**：
   - 优先读取 `<dataRoot>/data/`（或环境变量 `STARRAIL_DATA_DIR`）。
   - 若本机存在活跃 `StarRailMagicData` 服务（查 `services.json`），业务模块亦可通过其只读 HTTP 端点兜底获取。
   - **缺 `art-hd`**：视觉图鉴正常启动，立绘自动回退 `icons-common` 128×128 图标占位，显示可关闭轻提示横幅。
   - **缺 `core-meta`**：不得白屏或崩溃，展示引导页显示当前 `<dataRoot>/data/` 路径，并引导通过 `StarRailToolbox` 下载基础数据包或重新指定共享目录。
3. **共享用户存档前向无损原子读写（带乐观锁 `rev`）**：
   - 所有写入均采用「读旧文件 → **前向无损合并（保留未知顶层域与未知子字段，严禁白名单整块覆盖）** → 写临时文件 → 原子 `os.replace`」。
   - **`user/inventory.json`**（`schema: "starrail-inventory-v1"`，开拓力上限按游戏现行 **300** 对齐）：
     ```json
     {
       "schema": "starrail-inventory-v1",
       "rev": 12,
       "updatedAt": "2026-12-02T08:00:00Z",
       "source": "ocr",
       "items": { "110111": 45 },
       "stamina": {
         "power": 180,
         "powerMax": 300,
         "reservedPower": 1200,
         "fuel": 12,
         "fuelPowerValue": 720,
         "totalAvailablePower": 2100,
         "stellarJade": 16000
       }
     }
     ```
     > **兼容与扩展约定**：读取方应同时兼容旧别名 `current`→`power`、`max`→`powerMax`、`reserve`→`reservedPower`；写入方必须保留 `stamina` 内的扩展字段（如 `fuel`、`stellarJade`）以及顶层未来扩展域（如 `characters`、`lightCones`、`relics`）。
   - **`user/farm_plan.json`**（`schema: "starrail-farm-plan-v1"`，跨模块刷取计划契约，由 `StarRailCalc` 产出、`StarRailRunner` 消费）：
     ```json
     {
       "schema": "starrail-farm-plan-v1",
       "rev": 3,
       "updatedAt": "2026-12-02T08:05:00Z",
       "source": "calc",
       "rows": [
         { "domainType": "calyx_crimson", "domainId": "calyx_nihility_penacony", "itemId": "110223", "runs": 18, "priority": 1 }
       ]
     }
     ```
4. **运行时服务发现（`services.json`）**：
   - 模块启动本地 HTTP 服务后注册到 `<dataRoot>/services.json`，退出时注销；调用方须先校验 PID 存活或 `/api/status` 探活：
     ```json
     {
       "toolbox":   { "url": "http://127.0.0.1:8730", "pid": 10001, "version": "0.1.0" },
       "magicdata": { "url": "http://127.0.0.1:8731", "pid": 12345, "version": "1.4.1" },
       "calc":      { "url": "http://127.0.0.1:8732", "pid": 23456, "version": "1.3.1" },
       "ocr":       { "url": "http://127.0.0.1:8733", "pid": 34567, "version": "0.2.0" },
       "runner":    { "url": "http://127.0.0.1:8734", "pid": 45678, "version": "0.1.0" }
     }
     ```

### 4.2 `--uac-admin` 模式下本地写接口安全基线
因生态桌面端统一以管理员权限运行（`--uac-admin`），所有具有文件写入、外部配置修改或进程拉起副作用的本地 `POST` / `PUT` / `DELETE` 接口（尤其是 `StarRailRunner`、`StarRailToolbox` 等）须满足：
1. **严格仅绑定回环地址**：HTTP 服务仅监听 `127.0.0.1`，严禁监听 `0.0.0.0`。
2. **校验 `Host` 与 `Origin` / `Referer`**：拒绝非 `127.0.0.1:<port>` / `localhost:<port>` 的 `Host`（防 DNS Rebinding）；若请求携带 `Origin`，仅放行自身源与 `http://127.0.0.1:8730`（Toolbox 宿主 iframe），拦截任何公网网页发起的跨站 CSRF。
3. **强制 `Content-Type: application/json`**（避免浏览器简单表单无预检提交），高危执行接口（如修改外部 YAML、拉起外部程序）建议叠加同源随机会话令牌（由页面 HTML 注入，确保 Toolbox iframe 同源内嵌正常携带）。

### 4.3 Windows 本地探活与冷启动性能约定
1. **先查内核监听表，禁止盲连未开启端口**：批量探活前**必须**通过 `iphlpapi.GetTcpTable` 一次性获取本机 `LISTEN` 端口集合（耗时 < 1 ms），仅对确已监听的端口发起 HTTP 请求（若受限沙箱返回非 0 错误码，再平滑降级为直接探测）。
2. **本地回环请求强制绕过系统代理**：访问 `127.0.0.1` / `localhost` 必须显式使用 `ProxyHandler({})`，避免 Clash/v2ray 等系统代理造成延迟或 502 劫持。
3. **单实例毫秒级唤醒**：优先通过 Win32 `FindWindowW` 按窗口标题前置已有实例，其次查 `services.json` 校验 PID，避免启动阶段全端口阻塞扫描。
4. **首屏非阻塞渲染**：桌面前端严禁将远端网络请求（镜像测速、Release 查询）阻塞在首屏初始化链路中，必须先渲染本地状态，后台延迟异步刷新。

### 4.4 `StarRailMagicData` 本地 HTTP 稳定契约（默认 `127.0.0.1:8731`）
| 端点 | 方法 | 用途 |
|---|---|---|
| `/manifest.json`, `/data.json`, `/data.js`, `/trace-data.js`, `/srdata.js` | `GET` | 优先映射 `<dataRoot>/data/` 提供只读底库（带 `ETag`） |
| `/assets/{icon,image,bg}/*` | `GET` | 优先映射 `<dataRoot>/data/assets/`（`ETag` + 缓存头） |
| `/api/status` / `/api/hub/status` | `GET` | 服务存活探针、应用版本与三层底库就绪状态 |
| `/api/hub/data-root` | `POST` | 切换 `<dataRoot>` 并同步更新 `bootstrap.json` |
| `/api/inventory` / `/api/inventory/clear` | `GET` / `POST` | 共享背包材料与体力读写（透传 `<dataRoot>/user/inventory.json`） |
| `/api/app/*` | `GET` / `POST` | MagicData 应用本体版本检查、更新与回滚 |

> **通用探活约定**：生态内所有桌面子模块均须提供 `GET /api/status` 并返回 JSON（标准字段：`{"ok": true, "id": "<module-id>", "version": "<ver>", "pid": <pid>, "embedded": <bool>}`），供 Toolbox 探活、单实例识别与 `--smoke-test` 共用。

### 4.5 Python 运行时、UTF-8 编码、原子写盘与公共镜像策略
1. **Python 最低版本基线**：全生态统一最低支持 **Python 3.10+**（桌面发行包内置运行时同步对齐）。
2. **强制 UTF-8 与原子写盘**：
   - 所有读写 JSON / YAML / 文本文件的 `open()`、`read_text()`、`write_text()` **必须显式声明 `encoding="utf-8"`**，杜绝 Windows 默认 GBK 乱码坑。
   - 所有跨模块共享存档（`user/*.json`）与关键配置（`bootstrap.json`、`services.json`、`manifest.json`）写盘强制采用**同目录临时文件 + `os.replace` 原子替换**，防并发或异常断电导致文件截断损坏。
3. **公共 GitHub 下载镜像池 vs 私网代理**：
   - 明确区分面向所有用户的**公共 GitHub 加速镜像回退链**（直连兜底 `""` 必选，支持用户在 `<dataRoot>/user/settings.json` 自定义覆盖）与**开发者个人私网代理**（严禁写入任何源码、文档或 Release）。
   - 远端 HTTP 请求统一超时基线（连接 ≤ 8s、读取 ≤ 30s），统一 `User-Agent: StarRailHub/<module-id>/<ver>`。

---

## 5. Toolbox 内嵌宿主与模块图标协议

### 5.1 独立子进程隔离 + 多标签页内嵌协议
`StarRailToolbox` 支持两种打开模式（配置项 `defaultOpenMode: "embedded" | "window"`，存于 `<dataRoot>/cache/toolbox/settings.json`）：
- **内嵌标签模式（默认）**：Toolbox 以无窗口模式（`--no-gui`）拉起目标模块的**独立操作系统子进程**，待其本地 HTTP 服务就绪后，在顶部多标签栏以 `<iframe src="http://127.0.0.1:<port>/?embedded=1">` 承载显示。工具栏提供刷新（`↻`）与弹出独立窗口（`↗ 独立窗口`），关闭标签页或退出 Toolbox 时自动回收托管子进程。
- **独立窗口模式**：直接以独立进程拉起目标模块自带的 `pywebview` 独立窗口。

**支持内嵌的子模块须满足以下 4 项约定**：
1. **支持 `--no-gui` 启动参数**：仅启动本地 HTTP 服务并注册 `services.json`，不创建原生窗口，收到终止信号（`SIGTERM` / `terminate`）时优雅退出。
2. **嵌入态隐藏自定义标题栏**：前端检测 `new URLSearchParams(location.search).get('embedded') === '1' || window.self !== window.top`，若为真则给 `document.documentElement` 添加 `sr-embedded` 类，通过 CSS 隐藏自身品牌标题、拖拽区与最小化/最大化/关闭按钮。
3. **严禁强依赖 `window.pywebview`（关键）**：在 `--no-gui` + `iframe` 模式下前端**不存在** `window.pywebview` 对象。诸如「选择 `<dataRoot>`」「选择外部工具目录」等系统文件/目录弹窗，必须由模块本地 HTTP 后端接口弹出原生对话框（或配合路径输入框 + 自动探测），绝不得直接假设 `window.pywebview` 存在。
4. **注册声明**：在 `module.json` 或 Toolbox 注册表中声明 `"supportsEmbed": true`。

### 5.2 模块应用图标发现规范
Toolbox 的启动台与商店列表（`/api/modules/<id>/icon`）按以下优先级自动发现模块图标：
1. `module.json` 中显式声明的 `"icon"` 相对路径（如 `"web/assets/app.svg"` 或 `"assets/app.svg"`）
2. 模块目录内标准约定路径（优先 `svg`，其次 `png`、`ico`）：
   - `web/assets/app.{svg,png,ico}`
   - `assets/app.{svg,png,ico}`
   - `_internal/web/assets/app.{svg,png,ico}`
   - `web/app.{svg,png,ico}`
   - `app.{svg,png,ico}`
3. 若均不存在，由 Toolbox 回退至内置分类 SVG 图标。

### 5.3 统一 CLI 启动参数、端口冲突防闪退、生命周期与日志落盘
- **标准 CLI 参数**：所有桌面应用入口统一支持以下 3 个基础参数：
  - `--no-gui`：仅启动本地 HTTP 服务，不创建原生窗口（供 Toolbox 内嵌态或后台调用）。
  - `--port <PORT>`：显式覆盖默认监听端口（默认使用第 6 节约定端口）。
  - `--smoke-test`：无头启动自检（校验本地路由、静态资源与基础依赖），通过后自动以退出码 `0` 退出（供 CI 与发版前门禁调用）。
- **端口占用与双开防闪退**：启动绑定默认端口若遇占用（`WinError 10048` / `EADDRINUSE`），先探活 `GET /api/status`：若返回的 `id` 与自身一致则复用已有实例（或按 §4.3 前置窗口），若被第三方程序占用则自动顺延空闲端口并同步写回 `services.json`，**严禁直接崩溃闪退**。
- **双向生命周期回收（防孤儿进程）**：子模块正常退出或收到 `SIGTERM` 时须从 `services.json` 注销自身记录；`StarRailToolbox` 关闭标签页或退出主窗口时须回收全部 `--no-gui` 托管子进程（配合 `atexit` / 窗口关闭事件兜底，避免后台残留僵尸进程）。
- **运行日志统一落盘**：所有模块运行时日志统一写入 `<dataRoot>/logs/<module-id>.log`（建议开启单文件大小轮转，上限 ≤ 2 MB），**严禁在程序 EXE 所在根目录生成 `.log` 文件**污染运行目录。

### 5.4 独立运行闭环（缺库引导、按需自拉底库、轻量自更新与可视化下载进度）
为确保未安装 `StarRailToolbox` 的用户也能 100% 独立、优雅地完成首次初始化与后续更新，所有桌面应用模块须遵循以下统一闭环协议：

1. **按需自拉 `StarRailCore` 底库（零重依赖）**：
   - 凡 `module.json.requires` 非空的独立模块（`StarRailMagicData`、`StarRailCalc`、`StarRailRunner`；`StarRailOCR` 可选触发），须内置纯 Python 标准库（`urllib` + `zipfile` + `hashlib`）的底库同步器，支持 §4.5 公共镜像回退链与直连兜底。
   - 严格按自身 `requires` 最小拉取缺失或 `sha256` 变更的分包（例如 `Calc` 仅拉取 `core-meta` + `icons-common`，绝不拉取 70 MB 的 `art-hd`）；已存在同版本分包直接跳过。
   - 解压落盘严格遵守 §3.3 **增量合并写入 `<dataRoot>/data/manifest.json`**（仅写入本次校验通过的分包，绝不覆盖其他模块已安装的分包记录）。
2. **轻量本体自更新与内嵌态防冲突**：
   - **非阻塞后台检测**：启动后异步查询本仓 GitHub Releases 最新 Tag（严禁阻塞首屏渲染），有新版时仅在顶栏或设置页显示星轨金点提示，不弹窗强行打断。
   - **增量补丁优先 + 自动回滚**：优先下载 `<DirName>-<ver>-app-patch.zip`（< 1 MB）并校验 `.sha256`，先备份旧业务文件再原子覆盖，失败自动回滚；若新版本无增量包（涉及 `_internal` 或运行时大改），清晰提示并提供一键跳转最新完整包下载页。
   - **Toolbox 内嵌态防冲突**：当处于 `html.sr-embedded` 内嵌态时，模块内的“应用本体更新/原地重启”按钮自动切换为提示“由 `StarRailToolbox` 统一更新”，严禁子进程原地重启导致多标签 iframe 断连。
3. **统一「首次启动 / 缺底库引导界面」（3 步星轨居中卡片）**：
   - 触发条件：`bootstrap.json` 未配置、`<dataRoot>` 不可访问、或本模块 `requires` 任一分包缺失/目录为空。
   - 采用统一星穹黑金居中卡片（同时适配独立窗与内嵌态），完成 3 步闭环：
     1. **定位/选择 `<dataRoot>`**：自动探测已有共享目录；未找到时给出默认建议路径（如 `D:\StarRailHubData`）与「选择目录」按钮（经本地 HTTP 后端调用系统目录框，严禁依赖 `window.pywebview`）。
     2. **展示分包清单 + 一键初始化**：明确列出所需 `StarRailCore` 分包名与预计总大小，提供香槟金主按钮「一键下载并初始化」，底部弱提示可按需配合 `StarRailToolbox` 统一管理。
     3. **校验就绪自动进入**：SHA256 校验与解压完毕后原子写入 `bootstrap.json` 与增量 `manifest.json`，无需重启自动刷新进入主界面。
4. **统一可视化下载进度与状态反馈规范（严禁命令行黑窗或无反馈假死）**：
   - 所有底库下载、模块安装与本体更新必须在 Web UI 内以统一进度组件呈现，**严禁弹出黑框命令行或无进度假死**。
   - **标准阶段状态机**：`connecting`（测速/连接镜像）→ `downloading`（下载中）→ `verifying`（SHA256 校验）→ `extracting`（解压落盘）→ `done`（完成）/ `error`（失败）。
   - **必显 UI 要素（所有数值强制 `font-variant-numeric: tabular-nums` 防抖动）**：
     - 科技蓝→香槟金渐变进度条（未知总大小时展示流畅微光 indeterminate 动画）；
     - 实时百分比、已下载/总大小（如 `3.9 MB / 6.1 MB`）、实时速率（如 `4.2 MB/s`）、当前命中镜像源名称；
     - 多包下载时显示包序号（如 `正在下载 icons-common.zip (2/2)`）；
     - 进行中支持「取消」，失败时展示明确中文报错原因与「切换镜像重试」按钮。
   - **统一进度 JSON 契约**（供 SSE 或 200~300 ms 轻量轮询）：
     ```json
     {
       "stage": "downloading",
       "stageLabel": "正在下载 icons-common.zip (2/2)",
       "percent": 64.2,
       "downloadedBytes": 4089446,
       "totalBytes": 6343884,
       "speedBps": 4404019,
       "mirror": "ghproxy.net",
       "done": false,
       "error": null
     }
     ```

---

## 6. `StarRailToolbox` 注册表与 `module.json` 字段对照（v2）

### 6.1 字段对照表（统一使用 `requires` / `optional`，正式废止旧字段 `dataPacks`）

| 字段 | 所在位置 | 必填 | 说明 |
|---|---|---|---|
| `id` | `registry.json` & `module.json` | 必填 | 唯一小写模块标识（`magicdata` / `calc` / `ocr` / `runner`） |
| `dirName` | `registry.json` | 必填 | 标准安装目录名（无连字符 PascalCase，与仓库名一致） |
| `aliases` | `registry.json` | 可选 | 历史目录名兼容列表（如 `["StarRail-MagicData", "StarRail MagicData"]`） |
| `name` | 两者 | 必填 | 简体中文展示名称 |
| `repo` | `registry.json` | 必填 | GitHub `owner/repo`（如 `MingShengZouZu/StarRailCalc`） |
| `type` | 两者 | 必填 | `"standalone-app"` 或 `"data-pack"` |
| `port` | 两者 | 必填（应用） | 默认本地 HTTP 端口（`8730`~`8734`） |
| `supportsEmbed` | 两者 | 可选 | 是否支持 `--no-gui` + iframe 内嵌（默认 `false`） |
| `requires` | 两者 | 必填 | 强依赖的 `StarRailCore` 分包列表（如 `["core-meta", "icons-common"]`；可为空数组 `[]`） |
| `optional` | 两者 | 可选 | 可选增强依赖（底库分包如 `"core-meta"` 或能力标识如 `"inventory.scan"`） |
| `provides` | 两者 | 可选 | 向生态提供的能力标识（如 OCR 的 `["inventory.scan", "stamina.scan"]`） |
| `exe` / `defaultExe` | `module.json` / `registry.json` | 推荐 | 启动可执行文件名；**Toolbox 优先读取模块根目录 `module.json` 的 `exe` 字段**，各仓库 EXE 名尽量与 `dirName` 一致（如 `StarRailOCR.exe`） |
| `icon` | `module.json` | 必填（应用） | 应用图标相对路径（如 `"web/assets/app.svg"` 或 `"assets/app.svg"`） |
| `version` | `module.json` | 必填（应用） | 语义化版本号（如 `"1.5.0"`）；**桌面应用仓以 `module.json.version` 为唯一运行态版本号真源**（若同时存在 `pyproject.toml` 或 `VERSION`，发版时必须保持严格一致）；`StarRailCore` 纯数据仓以 `VERSION` 为唯一真源 |
| `description` | `module.json` | 必填（应用） | 一句话简体中文模块简介 |
| `assetPattern` / `patchPattern` / `checksumPattern` | `registry.json` | 必填（应用） | Release 完整包、增量补丁包与 `.sha256` 匹配通配符 |
| `category` / `detectFiles` / `maxSizeMB` / `mirrors` | `registry.json` | 可选 | 分类标签、安装完整性探测文件、体积上限与独立镜像覆盖 |

> **桌面应用仓 `module.json` 12 个基础必填键**：`id`、`name`、`version`、`type`、`description`、`repo`、`port`、`exe`、`icon`、`requires`、`optional`、`supportsEmbed`（`StarRailToolbox` 自身可省略 `supportsEmbed`）。

### 6.2 标准注册表示例（`schema: "starrail-toolbox-registry-v2"`）
```json
{
  "schema": "starrail-toolbox-registry-v2",
  "coreData": {
    "repo": "MingShengZouZu/StarRailCore",
    "manifestAsset": "manifest.json",
    "mirrors": ["https://ghfast.top/", "https://ghproxy.net/", ""]
  },
  "modules": [
    {
      "id": "magicdata",
      "dirName": "StarRailMagicData",
      "aliases": ["StarRail-MagicData", "StarRail MagicData"],
      "name": "StarRailMagicData（视觉图鉴）",
      "repo": "MingShengZouZu/StarRailMagicData",
      "type": "standalone-app",
      "supportsEmbed": true,
      "port": 8731,
      "defaultExe": "StarRailMagicData.exe",
      "requires": ["core-meta", "icons-common", "art-hd"],
      "assetPattern": "StarRailMagicData-*-release.zip",
      "patchPattern": "StarRailMagicData-*-app-patch.zip",
      "checksumPattern": "*.sha256"
    },
    {
      "id": "calc",
      "dirName": "StarRailCalc",
      "aliases": ["StarRail-Calc"],
      "name": "StarRailCalc（养成计算器）",
      "repo": "MingShengZouZu/StarRailCalc",
      "type": "standalone-app",
      "supportsEmbed": true,
      "port": 8732,
      "defaultExe": "StarRailCalc.exe",
      "requires": ["core-meta", "icons-common"],
      "optional": ["inventory.scan", "stamina.scan"],
      "assetPattern": "StarRailCalc-*-release.zip",
      "patchPattern": "StarRailCalc-*-app-patch.zip",
      "checksumPattern": "*.sha256"
    },
    {
      "id": "ocr",
      "dirName": "StarRailOCR",
      "aliases": ["StarRail-OCR"],
      "name": "StarRailOCR（背包与开拓力识别）",
      "repo": "MingShengZouZu/StarRailOCR",
      "type": "standalone-app",
      "supportsEmbed": true,
      "port": 8733,
      "defaultExe": "StarRailOCR.exe",
      "requires": [],
      "optional": ["core-meta"],
      "provides": ["inventory.scan", "stamina.scan"],
      "assetPattern": "StarRailOCR-*-release.zip",
      "patchPattern": "StarRailOCR-*-app-patch.zip",
      "checksumPattern": "*.sha256"
    },
    {
      "id": "runner",
      "dirName": "StarRailRunner",
      "aliases": ["StarRail-Runner"],
      "name": "StarRailRunner（刷本执行器）",
      "repo": "MingShengZouZu/StarRailRunner",
      "type": "standalone-app",
      "supportsEmbed": true,
      "port": 8734,
      "defaultExe": "StarRailRunner.exe",
      "requires": ["core-meta", "icons-common"],
      "assetPattern": "StarRailRunner-*-release.zip",
      "patchPattern": "StarRailRunner-*-app-patch.zip",
      "checksumPattern": "*.sha256"
    }
  ]
}
```

**强制保护规则**：
- 安装/覆盖/卸载目标目录前，若检测到目录内存在 `.git`（开发态源码仓），**必须拒绝操作并给出明确提示**。
- 下载与安装必须支持多镜像源回退、`Range` 断点续传、SHA256 校验与原子解压回滚。
- 所有模块以独立操作系统子进程（`subprocess.Popen`）运行，崩溃与运行时环境彻底隔离。

---

## 7. 打包与发版规范

### 7.1 桌面应用仓（双包齐发 + SHA256 + Windows 公共底座）
所有桌面应用（`StarRailMagicData`、`StarRailCalc`、`StarRailOCR`、`StarRailRunner`、`StarRailToolbox`）发正式 Release 时：
1. **双包齐发 + 校验文件**：
   - 打包输出目录全生态统一为 **`dist/`**（严禁另造 `release/` 等异名目录）。
   - 同时上传完整绿色发行包（`<DirName>-<ver>-release.zip`，含 `--onedir` 完整运行时与 `<DirName>.exe`）与轻量增量补丁包（`<DirName>-<ver>-app-patch.zip`，< 1 MB，**仅允许包含业务代码、前端静态资源与 `module.json`**，严禁包含 `_internal/` 与任何用户数据/底库素材）。
   - 同步上传同名 `.sha256` 校验文件，统一采用 GNU 标准格式（`<64位小写hex>  <文件名>`，中间两个空格）。
2. **PyInstaller + pywebview 统一底座**：
   - `--onedir` 零解压秒开 + 同级 `<exe>.config` 开启 `<loadFromRemoteSources enabled="true"/>`（防 `Zone.Identifier` 触发 `.NET 0x80131515`）。
   - 初始化 `pywebview` 前将 `pythonnet/runtime` 镜像至纯 ASCII 路径 `%LOCALAPPDATA%\StarRailHub\pythonnet_rt`，兼容中文路径。
   - 统一启用 `--uac-admin`，Toolbox 拉起子模块时自动继承权限，全程仅一次 UAC 确认。

### 7.2 `StarRailCore` 纯数据仓（三层分包 + 独立清单）
- 仅通过 `scripts/pack.py`（内置 `validate.py` 55 项门禁）生成并发布 `core-meta.zip`、`icons-common.zip`、`art-hd.zip`（均附 `.sha256`）与独立 `manifest.json`，不产出 EXE 或补丁包。

### 7.3 仓库与发行包根目录清洁规范
为保持所有生态仓库的源码树与用户解压后的运行目录清爽统一，严格约束根目录文件白名单：
1. **Git 仓库根目录白名单**：
   - 仅允许保留标准项目元信息与配置文件：`.gitignore`、`.gitattributes`、`LICENSE`、`README.md`、`VERSION`、`module.json`、`pyproject.toml`、`requirements.txt`（及可选 `.editorconfig`）。
   - **本地 AI 规则不传远端**：`AGENTS.md` 属于本机开发协作规则（推荐通过全局 `~/.gemini/config/AGENTS.md` 动态引入 `StarRailCore/docs/AGENTS.template.md`），**必须写入 `.gitignore`，严禁提交至 GitHub 远程仓库**。
   - **严禁**在仓库根目录散落业务源码（`*.py`）、前端页面/样式/脚本（`*.html`/`*.css`/`*.js`）、辅助批处理（`*.bat`/`*.ps1`）、日志或临时调试文件——一律归入 `scripts/`、`web/`（或 `<pkg>/`）、`docs/`、`tests/`、`config/` 等语义化子目录。
   - **严禁将构建/运行产物提交进 Git**：所有桌面应用仓的 `.gitignore` 必须包含公共基线：`AGENTS.md`、`*.exe`、`*.exe.config`、`_internal/`、`build/`、`dist/`、`__pycache__/`、`.pytest_cache/`、`*.log`。
   - **CI 门禁对齐**：桌面应用仓推荐标配 `.github/workflows/ci.yml`（push/PR 自动执行单元测试与 `--smoke-test`）；若 `README.md` 挂载了 GitHub Actions CI 徽章，所指向的 workflow 文件必须真实存在。
2. **绿色发行包（`*-release.zip`）解压根目录清洁**：
   - 用户解压后根目录只允许保留主程序 `<DirName>.exe`、`<DirName>.exe.config`、`module.json` 以及运行时必需子目录（`_internal/`、`web/`、`config/` 等）；**严禁混入 `tests/`、`docs/`、`*.bat`、`.git/`、`__pycache__/` 或临时日志**。

---

## 8. 统一视觉与设计语言规范（StarRailHub Design System v1）

为确保全生态所有桌面子模块在独立运行与 Toolbox 多标签页内嵌切换时具备高度一致的“全家桶”观感，统一以**「星穹黑金智库 / 列车终端（Astral Express Data Bank）」**作为基准视觉语言。

### 8.1 标准色彩与 CSS Token（`--sr-*`）
所有前端模块必须在 `:root` 中定义并优先使用以下标准变量（旧模块可保留原有变量别名映射到 `--sr-*`，逐步收敛；禁止各模块自行切换主强调色导致蓝紫/金黑分裂）。

> **Token 参考模板**：`StarRailCore` 仓库提供独立的纯参考样式文件 [docs/sr-tokens.css](sr-tokens.css) 供各前端仓直接拷贝或校验对齐，避免手抄色值漂移；该文件仅存于源码仓 `docs/`，**不打入 `core-meta.zip`** 运行态数据包。

```css
:root {
  color-scheme: dark;

  /* 1. 底色与层次（深空黑曜石系） */
  --sr-bg: #080b14;                      /* 页面与 WebView2 初始底色（BG_COLOR 同步为此值） */
  --sr-bg-2: #0e1320;                    /* 次级背景 / 侧边栏 / 弹窗底 */
  --sr-surface: rgba(15, 20, 33, 0.84);  /* 标准卡片与面板底 */
  --sr-surface-hi: rgba(22, 28, 46, 0.92); /* 悬停 / 抬升态卡片底 */

  /* 2. 描边与分割线（香槟金微光系） */
  --sr-line: rgba(228, 195, 120, 0.16);      /* 常规边框与分割线 */
  --sr-line-strong: rgba(228, 195, 120, 0.42); /* 悬停 / 聚焦 / 选中边框 */

  /* 3. 文字层级 */
  --sr-txt: #edf0f7;                     /* 主正文与标题 */
  --sr-txt-2: #c6cfdf;                   /* 次要说明文案 */
  --sr-dim: #8f9bb2;                     /* 弱提示 / 标签 / 占位符 */

  /* 4. 品牌主色与辅助色（全生态统一以星穹香槟金为主强调色） */
  --sr-gold: #e4c378;                    /* 品牌主色、选中态、主操作强调 */
  --sr-gold-hi: #f6e0a2;                 /* 金色高光文字 / 悬停态 */
  --sr-gold-soft: rgba(228, 195, 120, 0.14); /* 金色柔和底色 */
  --sr-tech: #6ea8fe;                    /* 科技蓝辅助色（进度条 / 信息提示 / 次级链接） */
  --sr-tech-soft: rgba(110, 168, 254, 0.14);

  /* 5. 语义状态色（全生态统一） */
  --sr-ok: #34d399;
  --sr-ok-soft: rgba(52, 211, 153, 0.14);
  --sr-warn: #f5b95b;
  --sr-warn-soft: rgba(245, 185, 91, 0.14);
  --sr-danger: #ef6f7c;
  --sr-danger-soft: rgba(239, 111, 124, 0.14);

  /* 6. 稀有度色（角色 / 光锥 / 材料 / 遗器统一） */
  --sr-r5: #e0b45c;
  --sr-r4: #b07fe0;
  --sr-r3: #5a9fd4;
  --sr-r2: #6cbb8a;
  --sr-r1: #8a8f99;

  /* 7. 圆角与动效基准 */
  --sr-radius: 12px;                     /* 面板 / 卡片 */
  --sr-radius-sm: 8px;                   /* 按钮 / 输入框 / 下拉 */
  --sr-radius-pill: 999px;               /* 徽章 / 筛选胶囊 */
  --sr-ease-out: cubic-bezier(0.22, 1, 0.36, 1);
  --sr-ease-std: cubic-bezier(0.4, 0, 0.2, 1);
  --sr-dur-fast: 150ms;
  --sr-dur-mid: 240ms;
  --sr-dur-slow: 360ms;
}
```

- **背景氛围层**：允许在 `--sr-bg` 之上叠加极淡的金色/科技蓝径向光晕与 `48px` 星轨微网格（`rgba(228, 195, 120, 0.028)`），可选引用 `StarRailCore` 提供的 `assets/bg/starfield.png`。
- **WebView2 原生窗口底色**：所有桌面应用在 `webview.create_window(..., background_color="#080b14")` 中统一使用 `#080b14`，避免冷启动或切页时出现色差闪烁。

### 8.2 字体与排版规范
- **统一字体栈**：
  ```css
  font-family: "HarmonyOS Sans SC", "PingFang SC", "Microsoft YaHei", system-ui, sans-serif;
  ```
- **等宽数字（强制）**：所有面板属性、养成材料数量、体力计时、版本号、端口号、百分比进度条必须声明 `font-variant-numeric: tabular-nums;`，确保数值刷新或切换时不发生水平抖动。
- **正文字号基准**：桌面正文 `14px ~ 15px`（行高 `1.55 ~ 1.6`），弱提示与徽章 `12px ~ 12.5px`，模块主标题 `17px ~ 18px`。

### 8.3 窗口外壳、顶栏与内嵌态一致性
1. **无边框桌面窗口外框**：独立窗口态（`body.desktop-frameless`）统一保留 `1px` 细金内描边（`box-shadow: inset 0 0 0 1px rgba(228, 195, 120, 0.18)`）。
2. **顶栏与导航高度（按窗口形态分级）**：
   - **Toolbox 多标签宿主顶栏**：`42px ~ 44px`（紧凑资源管理器式标签栏，最大化内嵌模块垂直可视面积）。
   - **独立应用 · 紧凑无主导航型**（如 `StarRailCalc`、`StarRailOCR`、`StarRailRunner`）：`44px ~ 48px`。
   - **独立应用 · 宽窗主导航/搜索型**（如 `StarRailMagicData`）：`52px ~ 56px`。
   - 顶栏统一采用毛玻璃底 `rgba(8, 11, 20, 0.86)` + `backdrop-filter: blur(14px)` 与星金微光底线；右侧窗控按钮统一 `32px × 28px`、圆角 `6px`，关闭键悬停红底白字（`rgba(239, 111, 124, 0.85)`）。
   - **Toolbox 内嵌态（`html.sr-embedded`）**：隐藏自身品牌标题、拖拽区与窗口控制键；若模块自带二级导航栏，统一收紧至 `44px` 高度并左对齐，且不得强依赖 `window.pywebview`；主容器统一采用 `height: 100vh; overflow-y: auto` 防止在 iframe 中出现内外双滚动条。
3. **布局防抖、空态降级与窗口标题**：
   - 必须声明 `html { scrollbar-gutter: stable; overflow-x: clip; }`，防止筛选/切页导致滚动条显隐引发页面横跳。
   - 统一使用暗色细滚动条（宽 `7px`，轨道透明，滑块 `rgba(228, 195, 120, 0.22)`，悬停 `rgba(228, 195, 120, 0.44)`）。
   - **底库缺失优雅降级**：凡强依赖 `StarRailCore` 的桌面应用，当 `<dataRoot>/data/` 缺失或分包不全时，严禁白屏或直接抛错卡死，必须渲染统一的暗色星轨引导卡片（提示通过 `StarRailToolbox` 一键同步或重新选择 `<dataRoot>`）。
   - **独立窗口标题与任务栏图标**：独立窗显式绑定 `app.ico`，窗口标题统一格式 `<模块标准名>` 或 `<中文名> · <模块标准名>`。

### 8.4 核心控件层级与动效准则
- **按钮三层级**：
  - **主按钮（Primary）**：香槟金渐变底（`linear-gradient(180deg, #f3d68f, #d7ae5a)`）+ 深色字 `#14120c`（用于「启动 / 确认 / 立即更新 / 开始扫描」）。
  - **次按钮（Secondary）**：`rgba(15, 20, 33, 0.82)` 半透明底 + `1px solid var(--sr-line)`，悬停提亮描边至 `var(--sr-line-strong)`。
  - **危险按钮（Danger）**：`var(--sr-danger-soft)` 底 + `rgba(239, 111, 124, 0.4)` 描边 + `#ffd5d9` 文字（用于「卸载 / 清空 / 强制停止」）。
- **GPU 合成动效与无障碍**：
  - 交互动画优先仅操作 `transform` 与 `opacity`，严禁在高频筛选列表或大网格上做触发回流的宽高过渡动画。
  - 所有模块必须尊重 `@media (prefers-reduced-motion: reduce)`，关闭非必要装饰动画。

### 8.5 全家桶应用图标规范
- 所有桌面模块在 `web/assets/app.svg` 或 `assets/app.svg`（以 `module.json` 的 `icon` 字段声明为准，同步提供 Windows 打包用 `app.ico`）提供同构风格图标：
  - **底板**：圆角矩形（半径约 `22%`），深空黑曜石渐变底（`#171e32` → `#090d18`）+ 细香槟金描边（`#e4c378`）。
  - **前景符号**：采用香槟星轨金（`#e4c378` / `#f6e0a2`）配少量科技蓝高光（`#6ea8fe`）绘制各模块专属几何徽记，保证在 Toolbox 启动台与 Windows 任务栏中呈现统一家族辨识度。

### 8.6 通用资源状态胶囊条与极简更新面板规范
为防止高频参考信息（体力/燃料/星琼）与辅助运维功能（更新面板）喧宾夺主、挤压各模块的核心工作区，统一采用以下克制的信息层级：
1. **星穹资源状态胶囊条（单行轻量，严禁系统 Emoji，按模块职责分级呈现）**：
   - **视觉形态**：采用**一体式低对比度毛玻璃微胶囊**（高度 `30px ~ 34px`，底色 `rgba(15, 20, 33, 0.65)`，`1px solid rgba(228, 195, 120, 0.14)`，圆角 `999px`），各项之间用 `1px` 极淡星金竖线分隔；主数值用 `var(--sr-txt)` + `tabular-nums`，上限/单位用 `var(--sr-dim)` 弱化，悬浮提示上次 OCR 扫描时间与折合总开拓力；**严禁**做成笨重的多列统计大卡片或生硬方框堆砌。
   - **图标美学硬红线（防廉价感）**：
     - **严禁使用系统彩色 Emoji（如 ⚡ 🔋 💎 🔥 📦 等）**作为界面功能图标或资源图标；
     - **图标两级标准（二选一）**：① **首选**：直接引用 `StarRailCore` 底库原版游戏图标（`<dataRoot>/data/assets/icon/item/`，`16px ~ 18px`，原汁原味融入星穹暗色）；② **备选**（无底库依赖或无对应素材时）：使用 **`16×16` 单色线性极简 SVG**（`stroke-width: 1.5`、`fill="none"`），统一着色 `var(--sr-gold)` 或 `var(--sr-dim)`（至多以 `var(--sr-tech)` 点缀），保持视觉克制统一。
   - **分级落位**：
     - `StarRailOCR`（采集端）：在扫描控制栏下方展示完整 4 项单行胶囊条（开拓力 / 后备开拓力 / 燃料 / 星琼），主体空间留给材料网格；
     - `StarRailRunner`（执行端）：仅在顶栏右侧或任务区右上角常驻精简开拓力胶囊（悬浮/点击展开后备开拓力、燃料与约可刷本数），不展示星琼，主角 100% 留给刷本队列；
     - `StarRailCalc`（规划端）：直接内联融入养成缺口总览条（折算可用体力与预计天数），服务决策而不独立堆砌；
     - `StarRailMagicData`（美学图鉴）：完全不展示体力与燃料，保持纯粹展馆氛围。
2. **独立模块极简更新面板（去重型运维化）**：
   - 独立桌面模块的更新界面应以**极简双卡片或轻量抽屉**呈现（① 软件本体版本 + 一键增量更新/进度条；② `StarRailCore` 底库版本 + 三包就绪徽章 + 同步/切换 `<dataRoot>`），严禁在前端暴露旧时代开发者抓取日志、离线重建或目录 diff 等繁杂运维界面；
   - 独立窗下点击新版本提示必须调用本地后端执行增量更新（或经后端 `webbrowser.open()` 跳转 Release），**严禁依赖前端 `<a target="_blank">`** 导致 WebView2 点击无响应。

---

## 9. GitHub 仓库主页（README / About / Release）统一规范

### 9.1 语言、命名与隐私底线
1. **统一简体中文**：所有仓库的 About 简介、`README.md` 与 GitHub Release 正文统一使用**简体中文**。
2. **命名对齐第 0 节**：统一使用无连字符 PascalCase（`StarRailHub`、`StarRailCore`、`StarRailToolbox`、`StarRailMagicData`、`StarRailCalc`、`StarRailOCR`、`StarRailRunner`），不得在新建或修订文案中使用已淘汰旧名。
3. **零隐私泄露**：严禁在 README、截图、示例配置或 Release 中暴露本机用户名、开发者个人目录、游戏 UID 或私网代理配置；示例路径统一写作 `<dataRoot>`、`D:\StarRailHubData` 或 `%LOCALAPPDATA%\StarRailHub`。

### 9.2 GitHub 仓库主页与 About / Topics 门面规范
- **About 简介标准句式**：
  `【StarRailHub 生态】<一句话核心定位> —— <核心能力/亮点>（<架构特征>）`
- **About Website 字段**：默认留空；若需填写，统一指向 `StarRailCore` 的最新规范地址或本仓库 Releases 页，不放个人临时链接。
- **Topics 必选公共标签**：`starrail`、`honkai-star-rail`、`starrailhub`（再补充 2~4 个模块专属标签，如 `dataset`、`encyclopedia`、`calculator`、`ocr`、`runner`、`toolbox`）。
- **右侧栏显示开关**：统一仅保留 `Releases`（关闭未使用的 `Packages`、`Deployments`、`Environments`），保持仓库主页整洁聚焦。
- **Social Preview（分享封面图，可选）**：默认留空；若制作封面图，须遵循第 8 节深空黑曜石底（`#080b14`）+ 香槟星轨金（`#e4c378`）风格。

### 9.3 `README.md` 标准视觉骨架（以 `StarRailMagicData` 居中 Hero 风格为全生态统一蓝本）
各仓库 `README.md` 统一采用**顶部居中 Hero 区 + 6 个带序号正文板块（`## 1.` ~ `## 6.`）**，确保 6 个仓库点开即呈现一致的全家桶视觉识别度：

- **顶部居中 Hero 区（`<div align="center"> ... </div>`）**：
  1. **应用图标**：桌面应用仓居中展示 `84×84` 的 `app.svg`（`<img src="<icon路径>" alt="<模块名>" width="84" height="84" />`）；纯数据仓 `StarRailCore` 可省略图标。
  2. **星徽标题**：`# ✦ <模块标准名>`
  3. **定位与亮点行**：`**【StarRailHub 生态】<一句话核心定位>**` + 下一行 3~4 个核心亮点（以 ` · ` 分隔）。
  4. **Badges 统一参数与配色**（`shields.io`，强制 `style=flat-square`，配色对齐第 8 节 Design System）：
     - `Release`：香槟金 `e4c378`
     - `Platform`（桌面仓 `Windows 10/11`）或 `Schema`（`StarRailCore` 用 `starrail-core-v1`）：科技蓝 `6ea8fe`
     - `CI`：GitHub Actions Workflow Status（`label=CI`）
     - `License`（`MIT`）：星辰灰 `8f9bb2`
  5. **页内锚点导航行**：一行快速跳转（例如 `[界面预览](#1-界面预览) · [生态全家桶](#2-starrailhub-生态全家桶导航) · [核心功能与边界](#3-核心功能与解耦边界) · [快速开始](#4-快速开始普通用户) · [开发与打包](#5-目录结构与开发测试打包)`），最后以 `---` 分隔。

- **正文 6 大标准板块（`## 1.` ~ `## 6.`）**：

1. **`## 1. 界面预览` / `## 1. 数据概览与三层分包基准`（大改必同步约束）**：
   - **桌面应用仓**：放 **1~3 张**当前版本的无边框暗色界面截图，统一存放在 `docs/screenshots/`（推荐 `.webp` 或压缩后的 `.png`，单图建议 ≤ 500 KB，严禁暴露游戏 UID 与本机真实路径）。排版上 **2 张核心主图采用 Markdown 2 列表格并排展示**，第 3 张（如有）用 `<details><summary>展开查看：...</summary>...</details>` 折叠以保持首屏紧凑。
   - **发版同步硬约束**：**凡是界面发生大改（布局重构、视觉主题调整、核心交互/页面增删），必须在发布该版本前同步重新截取最新界面图、替换过期截图，并同步修订 README 中的功能描述与快速开始说明**；严禁发布新大版本却在仓库主页遗留旧版截图或过时文案。
   - **纯数据仓（`StarRailCore`）**：改为展示当前版本数据规模统计表（角色/光锥/材料/遗器/校验项数量）与三层按需分包体积表，并在数据大版本更新时同步刷新数值。

2. **`## 2. StarRailHub 生态全家桶导航`（标准 Mermaid + 4 列表模板）**：
   - 统一附一张轻量 `mermaid` 生态关系图（`flowchart TB`），直观呈现 `StarRailCore` 单向数据供给与 `StarRailToolbox` 可选托管关系。
   - 统一采用以下 **4 列标准生态互联表**（将**当前仓库整行加粗**并标注`（当前仓库）`；尚未公开建仓的模块在仓库列写 `*即将公开*` 防止 404；旧仓在 GitHub 尚未重命名期间，展示文本统一写无连字符新名、超链接暂指当前真实 URL，改名后同步更新）：
     ```markdown
     | 生态模块 | 仓库 | 职责定位 | 默认端口 |
     | :--- | :--- | :--- | :--- |
     | `StarRailCore` | [MingShengZouZu/StarRailCore](https://github.com/MingShengZouZu/StarRailCore) | 0 号纯数据底库与三层按需分包、全生态契约总源 | 无 |
     | `StarRailToolbox` | [MingShengZouZu/StarRailToolbox](https://github.com/MingShengZouZu/StarRailToolbox) | 可选模块管家、多源下载器与多标签内嵌工作台 | `127.0.0.1:8730` |
     | `StarRailMagicData` | [MingShengZouZu/StarRailMagicData](https://github.com/MingShengZouZu/StarRailMagicData) | 纯视觉图鉴观察前端（角色 / 光锥 / 遗器 / 行迹图） | `127.0.0.1:8731` |
     | `StarRailCalc` | [MingShengZouZu/StarRailCalc](https://github.com/MingShengZouZu/StarRailCalc) | 独立养成材料计算与刷取规划工作台 | `127.0.0.1:8732` |
     | `StarRailOCR` | [MingShengZouZu/StarRailOCR](https://github.com/MingShengZouZu/StarRailOCR) | 零点击背包材料与开拓力 OCR 识别工具 | `127.0.0.1:8733` |
     | `StarRailRunner` | [MingShengZouZu/StarRailRunner](https://github.com/MingShengZouZu/StarRailRunner) | 自动化执行器前端（驱动外部小助手刷本） | `127.0.0.1:8734` |
     ```
   - 表格下方以引用块（`>`）**必须附带指向唯一规范源 `[StarRailCore/docs/CONTRACT.md](https://github.com/MingShengZouZu/StarRailCore/blob/main/docs/CONTRACT.md)` 的外链**。

3. **`## 3. 核心功能与解耦边界`**：3~5 条精炼要点，明确说明“做什么”与“不做什么”。

4. **`## 4. 快速开始（普通用户）`**：
   - **`StarRailToolbox` 自身**：直接引导用户从 GitHub Releases 下载完整包 `StarRailToolbox-*-release.zip`，解压后双击 `StarRailToolbox.exe` 启动，并在首次引导中选择共享目录 `<dataRoot>` 后一键安装其他模块。
   - **其他桌面应用仓**：分 `### 方式 A：通过 StarRailToolbox 一键安装（推荐）` 与 `### 方式 B：独立绿色版运行`（下载对应 `assetPattern` 完整包 `<DirName>-*-release.zip`，区分于增量补丁 `*-patch.zip`，解压双击 `<DirName>.exe` 运行与 `<dataRoot>` 首次引导）。
   - **纯数据仓（`StarRailCore`）**：明确说明普通用户无需手动下载，由 `StarRailToolbox` 按模块 `requires` 自动拉取并校验落盘至 `<dataRoot>/data/`；同时给出开发者本地同步命令（`python scripts/pack.py --install-local`）。

5. **`## 5. 目录结构与开发、测试、打包`**：精简目录树 + 本地启动、自动化测试与打包命令。

6. **`## 6. 免责声明与开源协议`**：声明游戏美术与文本版权归属米哈游（HoYoverse），本项目仅作非商业工具与数据展示，附上游致谢与 `LICENSE` 链接。

### 9.4 GitHub Release 发布页标准格式与改动收口闭环门禁
- **改动收口与推送/发版闭环规范（防漏推漏发、防漏截图）**：
  - 凡完成一轮面向用户的整改、功能新增或 Bug 修复且用户要求收口/发布时，必须一次性走完完整 5 步闭环：
    1. **UI 变更自动重截**：若本次涉及任何界面可见改动（布局、视觉、组件、状态条、弹窗等），**必须由助手在收口阶段自动启动本地服务并通过脚本/浏览器自动重新截取 `docs/screenshots/`（≤ 500 KB、脱敏无 UID/路径）并同步更新 `README.md` 描述**，严禁跳过或甩给用户手动截图；
    2. 运行本地测试与 `check_repo_contract.py` 全绿；
    3. 同步递增 `module.json.version`（及 `VERSION`/`pyproject.toml`）并重新构建 `dist/` 双包 + `.sha256`；
    4. `git commit` 并推送至 `origin/main`；
    5. 打对应 `v<ver>` Tag 并发布/更新 GitHub Release 与全部资产。
  - **严禁**只改完本地代码就结束交付而遗漏自动重截、推送或 Release 同步；若用户明确指示“先改本地、暂不推送”，回复末尾须醒目标注「当前仅本地落盘，尚未推送/发布」。
- **发版前主页同步门禁**：每次打 Tag 发版前须自检：① 若 UI/功能大改，`docs/screenshots/` 与 `README.md` 已同步更新；② About 简介与生态互联表无死链、无旧名；③ Release 资产命名符合第 7 节约定且附带 `.sha256`。
- **标题格式**：`v<x.y.z> — <一句简体中文核心摘要>`
- **正文骨架**：
  1. `## 核心更新`（面向用户的可见变化）
  2. `## 修复与优化`（问题修复、性能与契约对齐）
  3. `## 发行资产说明`（表格明确区分完整包、增量补丁包与 `.sha256`；纯数据仓列出 7 个标准资产）
  4. `## 升级与生态说明`（标注最低兼容 `StarRailCore` schema 或 `CONTRACT.md` 版本）

---

## 修订记录

- **v2.5.4（2026-12-02）**：
  - 调整 §7.3 根目录清洁白名单：**`AGENTS.md` 归为本机开发规则并纳入 `.gitignore` 基线，不再提交至 GitHub 远程仓库**（改由本机全局规则动态引入 `StarRailCore/docs/AGENTS.template.md`），同步更新 `check_repo_contract.py` 拦截误提交。
- **v2.5.3（2026-12-02）**：
  - 将**「UI 可见改动自动重截 `docs/screenshots/` 并刷新 `README.md`」**正式前置为 §9.4 收口闭环的第 1 步，明确须由助手自动完成抓图更新，严禁跳过或留给用户手动截取。
- **v2.5.2（2026-12-02）**：
  - **精修 §8.6 资源状态胶囊与图标美学硬红线**：严禁使用系统彩色 Emoji（⚡ 🔋 💎 等）充当界面图标；确立资源图标两级标准（首选 `StarRailCore` 原版游戏图标，备选 `16×16` 单色线性星轨金/星灰 SVG），并收紧为低对比度一体式毛玻璃微胶囊。
  - **新增 §9.4 改动收口与推送/发版闭环规范**：明确完成用户整改/发版任务时须一次性完成自检 → 版本号递增/重新打包 → commit & push → Tag & Release 资产同步，杜绝漏推漏发。
- **v2.5.1（2026-12-02）**：
  - 新增 **§8.6 通用资源状态胶囊条与极简更新面板规范**：明确开拓力/后备/燃料/星琼采用单行 `32~36px` 轻量胶囊并按模块职责分级呈现；约束独立模块更新界面保持极简双卡片/抽屉（禁止残留开发者重型运维面板）且严禁在 WebView2 中依赖 `<a target="_blank">` 触发更新。
- **v2.5（2026-12-02）**：
  - 新增 **§5.4 独立运行闭环规范**：正式定稿未装 Toolbox 时的三大独立体验协议——① 按 `requires` 零重依赖自拉 `StarRailCore` 底库（强制增量合并 `manifest.json`）；② 后台非阻塞轻量本体自更新（优先 `*-app-patch.zip` 校验覆盖与回滚，内嵌态避让防断连）；③ 统一 3 步星轨居中「首次/缺库引导界面」。
  - 新增 **统一可视化下载进度与状态反馈规范**（§5.4 第 4 条）：严禁命令行黑窗或无反馈假死，统一阶段状态机、进度条/`tabular-nums` 速度与镜像显示、取消/重试交互及标准进度 JSON 契约。
- **v2.4（2026-12-02）**：
  - **源码与工程基线**：确立版本号单点真源（桌面仓以 `module.json.version` 为准并与 `pyproject.toml`/`VERSION` 一致；`StarRailCore` 以 `VERSION` 为准）、Python 3.10+ 最低版本基线、强制 `encoding="utf-8"` 与 `os.replace` 原子写盘、`.gitignore` 公共基线与 CI workflow 真实性约束（§4.5 / §6.1 / §7.3）。
  - **运行态、探活与生命周期补齐**：规范 `GET /api/status` 标准探活字段（§4.4）；新增 §5.3 统一 CLI 启动参数（`--no-gui` / `--port` / `--smoke-test`）、端口占用双开防闪退、双向子进程回收与日志统一落盘 `<dataRoot>/logs/<id>.log`；明确桌面仓 `module.json` 12 个基础必填键（§6.1）。
  - **界面、网络与打包边界补齐**：明确公共 GitHub 镜像池与个人私网代理边界及请求超时/`User-Agent` 基线（§4.5）；补充底库缺失优雅降级卡片、内嵌态防双滚动条与独立窗口标题/图标规范（§8.3）；统一打包输出目录为 `dist/`、GNU 双空格 `.sha256` 格式与 `*-app-patch.zip` 清洁边界（§7.1 / §7.3）。
- **v2.3.4（2026-12-02）**：
  - 新增 **§7.3 仓库与发行包根目录清洁规范**：确立 Git 仓库根目录白名单（仅留元信息/配置文件，禁止散落业务源码/前端/`.bat` 及提交 `*.exe`/`*.exe.config`/`_internal/`）与绿色发行包解压根目录清洁口径，同步纳入 `check_repo_contract.py` 自动体检。
- **v2.3.3（2026-12-02）**：
  - 收紧单点维护铁律：规范文档彻底只留在 `StarRailCore/docs/CONTRACT.md`，下游仓库不再保留本地副本，统一外链线上规范并由根目录 `AGENTS.md` 自动指引。
  - `StarRailRunner` 正式公开，生态互联表模板补齐其 GitHub 正式链接。
- **v2.3.2（2026-12-02）**：
  - 将 §9.3 `README.md` 展示规范统一为 `StarRailMagicData` 视觉蓝本：居中 Hero 区（`84px` `app.svg` + `# ✦ 模块名` + `flat-square` 徽章含 `#8f9bb2` License + 页内锚点导航）+ `## 1.` ~ `## 6.` 章节骨架 + 2 图并排/`<details>` 折叠截图排版 + Mermaid 生态架构图与 4 列生态互联表。
- **v2.3.1（2026-12-02）**：
  - 细化第 9 节 GitHub 仓库主页规范：定死 Badges 风格与星轨配色、左对齐排版、可直接复制的 4 列生态互联表模板（含 `CONTRACT.md` 必选外链与改名过渡期规则）、截图格式/体积/脱敏口径、右侧栏门面开关与 `StarRailToolbox` 快速开始说明。
  - 新增**界面大改发版同步硬约束**（§9.3 / §9.4）：UI/布局/核心交互大改时，发版前必须同步替换 `docs/screenshots/` 截图并更新 `README.md` 描述。
- **v2.3（2026-12-02）**：
  - **全生态命名统一为无连字符 PascalCase**（`StarRailCore` / `StarRailToolbox` / `StarRailMagicData` / `StarRailCalc` / `StarRailOCR` / `StarRailRunner`），旧带连字符名归入 `aliases` 过渡兼容。
  - **正式纳入 `StarRailRunner`（`:8734`）**，并在 `<dataRoot>/user/` 预留跨模块刷取计划契约 `farm_plan.json`（`starrail-farm-plan-v1`）。
  - **修复 Toolbox 部分分包覆盖 `manifest.json` 的隐性坑**（§3.3 强制增量合并写入本地 `packs` 并核验目录非空）。
  - **对齐 `inventory.json` 实装 `stamina` 字段**（开拓力上限 300、`power`/`powerMax`/`reservedPower`/`fuel`/`stellarJade`）并确立前向无损合并原则。
  - **调整 `StarRailOCR` 注册表依赖**为 `requires: []`、`optional: ["core-meta"]`；补充 `registry.json` 与 `module.json` 完整字段对照，废止旧字段 `dataPacks`，确立 EXE 命名与 `exe` 字段优先级。
  - **补齐安全与边界约定**：新增 `--uac-admin` 本地写接口安全基线（§4.2）、内嵌态严禁强依赖 `window.pywebview`（§5.1）、视图渲染脚本不进 `StarRailCore`（§1/§3.1）、顶栏高度三档分级（§8.3）、图标路径对齐（§8.5）及 README 生态表未公开仓库防死链（§9.3）。
- **v2.2.1（2026-12-02）**：新增单点维护约定、`docs/sr-tokens.css` 参考模板与纯数据仓「快速开始」规范。
- **v2.2（2026-12-02）**：新增第 8 节统一视觉设计语言（StarRailHub Design System v1）与第 9 节 GitHub 仓库主页统一规范。
- **v2.1（2026-12-02）**：合并 Toolbox 生态规范，引入第 0 节命名总表、`StarRailOCR`、多标签内嵌宿主协议与 Windows 探活冷启动规范。
- **v2.0（2026-12-01）**：正式拆分 0 号纯数据底库 `StarRailCore`，确立三层按需分包模型与 `starrail-core-v1` 清单格式。
- **v1.0（2026-11-28）**：初始版本，确立单向解耦架构、`bootstrap.json` 共享目录规范与双包发版约定。
