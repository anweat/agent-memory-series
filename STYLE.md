# 配图与实验网页风格约定

所有配图和实验网页都放在这个目录下，之后会整体推到 GitHub。请保持风格一致。

## 配图（figures/chNN/）

- 每张图交付两个文件：`fig-N-M.svg`（源文件）和 `fig-N-M.png`（用 `rsvg-convert -w 2400` 渲染，2 倍清晰度）。
- 画布：viewBox 宽 1200，高度按内容定（一般 520–760），四周留白 ≥ 48。
- 背景：白色 `#ffffff`（实心矩形铺满，PNG 不要透明背景）。
- 字体：`font-family="Noto Sans CJK SC, Noto Sans SC, PingFang SC, sans-serif"`。容器里已装 Noto Sans CJK。
- 字号：图标题 34–38，加粗；正文/框内名称 24–26；说明文字 20–22；最小 18。
- 颜色（只用这些）：
  - 墨色 `#1f2328`（正文）、灰 `#6b7280`（次要文字）、线条 `#9ca3af`、浅网格 `#e5e7eb`
  - 主强调蓝 `#2563eb`，浅底 `#dbeafe`
  - 对比橙 `#ea580c`，浅底 `#ffedd5`
  - 辅助绿 `#16a34a`（只表示“好/命中”），红 `#dc2626`（只表示“坏/丢失”）
- 框：圆角 rx=12，描边 2；同类元素同样式；一张图里强调色只突出一个重点。
- 箭头：一个 `<marker>` 复用，颜色与线条一致。
- 每张图左上角是标题，标题写**结论**（例如“越往右越省，也越难找回原话”），不要只写话题。
- 右下角放一行小字署名：`Agent 记忆原理系列 · 第 N 章`（字号 18，灰色）。
- 示意图（非实测数据）必须在图内注明“示意，非实测数据”及参考来源。
- 不使用任何真实公司 logo、人物照片、受版权保护的角色或图片。
- 交付前用 `rsvg-convert` 渲染成 PNG，并**用 Read 工具打开 PNG 亲眼检查**：文字不溢出框、不重叠、不被裁切，中文正常显示。

## 实验网页（labs/chNN/index.html）

- 单文件 HTML，CSS/JS 全部内联，不加载任何外部资源，不发网络请求。
- 界面中文。跟随系统明暗主题（prefers-color-scheme），同时支持根元素 `data-theme="light"|"dark"` 覆盖。
- 380px 宽也能用，不出现横向滚动。不用 alert/confirm，不依赖 localStorage。
- 示例数据、简化假设要在页面上明确标注。
- 交付前：`node --check` 检查脚本；用 headless Chrome（`google-chrome --headless`）或 playwright 打开截图，用 Read 工具看截图确认没有报错、布局正常。

## 实验站点整合（所有实验网页组成一个站点）

- 站点根目录就是本仓库根目录：总览页 `index.html`，各章实验 `labs/chNN/index.html`。
- 每个实验页 `<body>` 最顶部放一条统一导航条（纯内联，不依赖外部 CSS）：
  ```html
  <nav class="site-nav"><a href="../../index.html">← Agent 记忆原理系列 · 实验室</a><span>第 N 章 · 章名</span></nav>
  ```
  样式：高 44px 左右，左侧链接、右侧灰色章名，底部 1px 分隔线，颜色跟随主题；380px 下章名可隐藏。
- 页面 `<title>` 统一为：`第 N 章实验室：章名 · Agent 记忆原理系列`。
- 页脚一行灰色小字：`Agent 记忆原理系列 · 第 N 章 · 示例数据，简化模型`。
- 截图检查时同时看明、暗两种主题（`data-theme`）。
