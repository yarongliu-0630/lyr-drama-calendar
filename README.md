# 追剧追综艺日历

- `web/index.html`：主页面（磨砂玻璃月历，已发布为 Claude artifact，数据存在 artifact 数据库里）
- `standalone/`：给国内使用的独立版。`build.py` 读取 `web/index.html`、`shim.js`、`ai.js`，生成 `index.html`（数据存浏览器本地，用国内 AI 复制提示词、粘贴导入更新）
- `print/`：可打印纪念册。`gen.py` + `data.json` 生成 `memory.pdf`（A4 横版）

已完结的剧会自动进入“看过”列表。
