# StarRailCore 仓库开发铁律（AGENTS.md）

- **唯一权威规范**：本仓库的 `docs/CONTRACT.md` 是 `StarRailHub` 全生态的唯一上游契约源。跨模块契约变更必须先在此落盘并递增版本号，同时更新文末修订记录。
- **0 号纯数据底库红线**：
  - `StarRailCore` 只包含上游抓取/清洗/校验/分包脚本、`data/raw/`、`data/trace-layout.json`、`sdk/srdata.js`、`static/assets/bg/starfield.png` 与文档。
  - **严禁**引入任何前端页面、视图渲染脚本（如行迹图渲染 JS）、GUI/EXE 或业务计算逻辑。
  - **严禁**将 `build/`、`dist/` 下的 77 MB+ 素材或压缩包提交进 Git（均通过 GitHub Releases 三层分包发布）。
- **命名与零隐私**：全生态统一无连字符 PascalCase（`StarRailCore` / `StarRailToolbox` / `StarRailMagicData` / `StarRailCalc` / `StarRailOCR` / `StarRailRunner`）；禁止使用旧名 `StarRailData`；严禁在代码、README 或 Release 中暴露本机用户名、个人路径或私网代理。
- **数据构建与发版门禁**：
  - 任何数据或构建脚本改动必须通过 `python scripts/validate.py`（55 项全绿）与 `python scripts/pack.py`。
  - 数据大版本发版前必须同步更新 `README.md` 中的数据统计表、分包体积表，并运行 `python scripts/check_repo_contract.py . --is-core` 自检通过。
