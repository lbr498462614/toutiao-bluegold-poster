---
name: toutiao-bluegold-poster
description: 头条号深蓝金 · 工程蓝图风知识海报——把一本书或一个概念做成一组 1500×2000（3:4）竖版海报：金色金属浮雕大标题、金色细线双框、蓝图线稿 SVG 图表、底部金句条与「AI 生成」页脚，封面配 AI 生成的金色 3D 主视觉（船锚、天平、罗盘一类），并附微头条文案 md。用于用户说「深蓝金海报」「工程蓝图风」「金色浮雕标题的知识卡片」「像《炒股的智慧》那套深蓝金风格」「按上次那个深蓝金风格做微头条」等请求；不用于极简学术风纸白 3:2 卡片（用 dushuren-toutiao 读书仁头条号），不用于发布到平台或裁剪已有图片。
version: 1.0.0
---

# 头条号 · 深蓝金工程蓝图风知识海报

《炒股的智慧》那一期已完整跑通：深海军蓝底 + 金色细线双框 + 金属浮雕大标题 + 金色 3D 主视觉，3:4 竖版、一页一主题。

**输入**：用户给的 docx 拆解文档（先 `read` 它的 textPath，不改原始副本），或直接给出的书中要点。
**默认交付**：7 张 3000×4000（3:4）PNG（01 封面 + 06 内容页）+ 一份微头条文案 md。内容不够可 6 页，别硬凑。
**素材都在本技能目录**：`assets/poster.css`（全部样式）、`assets/cover-template.html`、`assets/page-template.html`、`assets/chart-svg.svg`（蓝图折线图模板）、`references/版式与规范.md`（色板、模块速查、7 页骨架）、`references/文案公式.md`。

## 步骤

1. **读源文档，锁定数字口径**。书中数字、案例、人名只能来自源文档；一次任务的板书、日期、文件名都是参数。
   工作目录里若已有该书的卡片 HTML（`cards-<书名简称>/`），先看能不能复用。

2. **先读 `references/文案公式.md`，再写文案**。首句出 5 个候选、默认选「反差质疑」或「数字+身份代入」；定 7 页页目与每页标题（`前半句，<em>强调词</em>`），一页一个主题，内容有推进关系。

3. **搭 HTML**：在工作目录建 `cards-<书名简称>/`，把 `assets/poster.css` 复制进去；封面用 `assets/cover-template.html`，内容页用 `assets/page-template.html` 起手，只替换文字与 `.stack` 里的模块。
   - 模块 class 和适用场景查 `references/版式与规范.md` §2/§3；相邻两页换模块主角（数字页 `.metrics`、阶段页 `.stages`/`.phase`、对照页 `.buckets`/`.grid2`、步骤页 `.chain`/`.flow3`、误区页 `.myths`）。
   - 每页固定骨架：`.kicker` → `.hrule` → `.head`（h1+.sub）→ `.stack` → `.quote` → `.foot`（书名·栏目 / `AI 生成` / `0X / 07`）。
   - 窄栏正文手动 `<br>` 按语义断行（每行 8–12 字），不能拆的词用 `<span class="nw">…</span>` 绑住。

4. **封面主视觉**：`image generate` 画一枚金色 3D 静物（物件与书主题挂钩：船锚、天平、罗盘、钥匙、灯塔、沙漏…），提示词骨架在 `references/版式与规范.md` §5——纯深海军蓝背景、拉丝纯金、居中对称、**绝对不要文字/字母/数字/logo/水印**。
   再用 `image remove-background` 抠成透明 PNG 存到 `generated-images/`。**生成图右下角的 AI 水印抠完会留一块 alpha 残影**：读 alpha 通道把底部残块整条裁掉（如 `anchor-gold-cut.png` 的做法），再在封面 `.hero-anchor img` 用相对路径引用（`../generated-images/xxx-cut.png`）。
   不想 AI 生图时，可用金色线稿 SVG 画主视觉（写法见 `assets/chart-svg.svg`）。

5. **调 zoom 让版面填满 1500×2000**。`.poster` 内边距 82/84/72 → 内容区固定 1332×1846；先在内容页 `<head>` 里写
   `<style>.content { zoom: 1.24; width: 1074.2px; height: 1488.7px; }</style>`（即 width=1332/Z、height=1846/Z）。
   写完导出，用 `scripts/check_layout.py` 看「内部空档」：报了就是版面偏空 → zoom 调大（0.1 一档）；用 `scripts/check_footer.py` 看页脚：报「失踪」或「压框」→ zoom 调小。上一期各页落在 1.24–1.66 之间（少文字的页 zoom 大）。

6. **导出 PNG**：本机 Edge 无头 2 倍 → 3000×4000（窗口 1500×2000）：

   ```bash
   EDGE="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
   OUT="<工作目录>/知识卡片-<书名>"
   names=("01-封面" "02-主题B")
   htmls=("card1-cover" "card2-b")
   for i in 0 1; do
     n="${names[$i]}"; h="${htmls[$i]}"
     "$EDGE" --headless=new --disable-gpu --hide-scrollbars --no-first-run --no-default-browser-check \
       --force-device-scale-factor=2 --window-size=1500,2000 \
       --user-data-dir="<临时目录>/edgehead_x" \
       --virtual-time-budget=8000 --screenshot="$OUT/$n.png" \
       "file://<工作目录>/cards-<书名简称>/$h.html" 2>/dev/null
   done
   ```

   路径按本次工作目录替换；`user-data-dir` 用完删掉。**Git Bash 数组下标必须写 `${names[$i]}`，写成 `$names[$i]` 会串文件。**

7. **三重核验**（都要做）：
   - `python scripts/check_layout.py <输出目录>` —— 左右边距、底部留白、内部空档（这一风格外框铺满整页，7 张都查，不用 `--skip-first`）。
   - `python scripts/check_footer.py <输出目录>` —— 页脚是否还在底部（内容多了会被金句顶出画面，总览图上看不出来）。
   - 缩略图拼一张总览图 `read` 看整体节奏；再逐张 `image analyze`，重点找：孤字换行、断词难看、文字溢出框、页脚/金句被裁、错别字。发现就改那张 HTML 重导出，再复查一次。

8. **写微头条文案 md**：套 `assets/文案模板.md`，700–900 字，配图清单列 7 条，末尾留发布小贴士 + AIGC 标注块（格式照工作目录里最近的 `微头条文案-*.md`）。

9. **交付**：`artifact` 一次交付 7 张 PNG + 文案 md；提醒勾选「内容由 AI 生成」声明（图页脚正好有 `AI 生成` 小标）。

## 易错点

- **孤字换行是这风格的头号问题**：字号大（21–25px）、三栏窄卡多（`.sc-cell` / `.ruler` / `.trig` / `.myth`），几乎每页都会遇到。办法：缩短半句、手动 `<br>` 按语义断行、`<span class="nw">` 绑关键词（「50 / 200 日均线」「全仓锁死」「只卖不买」）。提前按断行写，比事后补快得多。
- **改字→变长→顶破页脚**：content 是 flex 撑满的，多一行可能把 `.quote` 和金句挤出去。改完必须重新导出 + `check_footer.py` + 看一眼底部。真挤了就把 zoom 降 0.05–0.1（或删一行字）。
- **zoom 不是越大越好**：1.6 以上说明该页字少（列表页、误区网格），整页放大后字仍然清晰，但如果文字被放大到溢出卡片时不合适——先看整体版式是否畸形。
- **版面偏空看「内部空档」而不是底部**：`.foot` 有 `margin-top:auto` 永远贴底，看起来不空但中间会有大洞；`check_layout.py` 报 `内部空档` 才是信号。
- **封面主视觉的水印**：AI 生成图的右下角水印抠图后会变成 alpha 小块，`PIL` 读 `alpha.getbbox()` 或逐行 `alpha.max()` 会看到底部还有内容 —— 裁掉再存（裁到主体包围盒 + 一点 padding）。
- **封面书名 188px 只放得下 ≤6 个汉字**（《炒股的智慧》正好 5 字）；7 字以上要么降到 150px 左右，要么拆两行。副标题、3 张 `.chip`、`.formula` 和金句都在一屏里，加东西要小心被挤走。
- **AI 只画主视觉，所有文字用 HTML**。AI 直出中文夹数字必崩。
- **品红色/橙色只给转折与警示**（`.callout`、`em.hl`、回撤带），别拿它当主色。
- **上传顺序**：01→07，头图放第一张；竖版在信息流只露上半截，标题在最上面。

## 成功标准

- 7 张 3000×4000，看一张能学到一个知识点，要点突出。
- 每张都有：金属浮雕标题或清晰 h1 + 金色模块 + 底部金句 + 带 `AI 生成` 的页脚。
- 无错字、无孤字换行、无溢出/重叠、页脚完整可见；相邻两页版式主角不重复。
- 文案 md 与图片序号一一对应；所有数字与源文档一致；文件都能打开。