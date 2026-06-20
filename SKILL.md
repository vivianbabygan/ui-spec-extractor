---
name: "ui-spec-extractor"
description: "Extracts UI specs from Figma links, website URLs, or images and writes DESIGN.md. Invoke when user wants UI rules, interactions, styles, components, or design handoff docs from references."
argument-hint: "[figma链接 | 网站地址 | 图片]"
---

# UI Spec Extractor

从 `Figma` 链接、网站地址、截图或设计图中提取界面结构、视觉样式、组件规则与交互行为，生成一份专业、结构稳定、可复用的 `DESIGN.md`。

这个 Skill 不是只靠临场写作输出文档，而是采用：

`证据采集 -> 模式路由 -> design-brief.json -> 脚本渲染 -> 文档校验`

的标准化流程。

## 何时使用

当用户出现以下意图时，使用本 Skill：

- “根据这个 `figma` 链接整理 UI 规范”
- “分析这个网站，输出设计规范”
- “根据这张截图总结样式和交互”
- “把这些页面沉淀成 `DESIGN.md`”
- “提炼组件规范 / 页面规范 / 设计 tokens / 交互规则”
- “给研发一份 design handoff / UI spec / 视觉规范”
- “做一份竞品 UI 拆解文档”
- “根据 Figma 或网页沉淀设计系统草案”

不适用于：

- 仅要求复刻页面代码，不需要文档沉淀
- 仅要求点评审美，不需要结构化规范输出
- 仅要求编辑单张图片

## 支持输入

支持以下一种或多种输入同时存在：

1. `Figma` 链接
2. 网站 URL
3. 用户上传图片、截图、线框图、设计稿

多来源同时存在时，冲突优先级如下：

1. `Figma` 设计源
2. 在线网站真实表现
3. 静态图片推断

如果静态图与网页表现不一致，优先记录“当前可运行页面”的真实行为，并在文档中说明差异。

## 目录结构

```text
.trae/skills/ui-spec-extractor/
├── SKILL.md
├── references/
│   ├── output-modes.md
│   └── evidence-schema.md
├── templates/
│   ├── DESIGN.base.md
│   ├── DESIGN.rnd-handoff.md
│   ├── DESIGN.design-system.md
│   └── DESIGN.competitor-review.md
├── scripts/
│   ├── select_mode.py
│   ├── render_design_doc.py
│   └── validate_design_doc.py
└── examples/
    └── design-brief.example.json
```

## 输出模式

优先阅读：

- `references/output-modes.md`
- `references/evidence-schema.md`

本 Skill 支持 4 种输出模式：

1. `base`
2. `rnd-handoff`
3. `design-system`
4. `competitor-review`

### 自动路由

如果用户没有明确指定模式，先运行：

```bash
python3 .trae/skills/ui-spec-extractor/scripts/select_mode.py --intent "<用户请求>"
```

若已整理出 `design-brief.json`，也可结合结构化内容判断：

```bash
python3 .trae/skills/ui-spec-extractor/scripts/select_mode.py --intent "<用户请求>" --input-json "<design-brief.json>"
```

## 工具规则

### Figma

- 必须优先通过 `figma MCP` 读取文件、页面、frame、component、style、prototype 等信息。
- 不要凭链接文本猜测设计内容。
- 若当前会话不可用 `figma MCP`、权限不足、文件未共享，明确告诉用户需要重新连接或补充访问权限。
- 若 `Figma` 与线上网页不一致，在文档中分别标记“设计意图”和“线上现状”。

### 网站

- 对网站地址，使用浏览器能力检查真实页面结构、关键状态、导航方式、悬停/点击/禁用/异常等表现。
- 优先记录“观察到的行为”，不要把常见 Web 习惯当成已证实事实。
- 若站点需要登录、内容不可访问、关键模块在 iframe 中不可读，必须在文档中标记限制。

### 图片

- 对截图、海报式设计稿、静态页面图，只提炼可见信息：布局、间距、颜色、字体风格、组件形态、层级关系、明显状态。
- 对无法从静态图确认的交互，只能写“推断”并注明依据。
- 不要臆造页面跳转、接口逻辑、微动效参数。

## 核心流程

### 第一步：识别输入与范围

先明确以下信息：

- 来源类型：`Figma` / 网站 / 图片 / 混合
- 分析范围：全站、单页、单个流程、单个组件库，还是若干重点页面
- 输出目标：偏研发交付、偏设计系统、偏竞品拆解，还是通用 `DESIGN.md`

### 缺失信息先问

当以下关键信息缺失时，不要直接开始大范围采集，而是先向用户确认：

- 分析范围：全站 / 单页 / 若干页面 / 单条任务流 / 单个组件库
- 输出用途：研发交付 / 设计系统沉淀 / 竞品拆解 / 通用规范归档
- 最终产物：仅 `DESIGN.md`，还是还要补充证据摘要、页面清单、组件表
- 文档语言：中文 / 英文 / 双语

若用户未说明且暂时无法澄清，可使用以下默认策略，并在文档开头写明假设：

1. 以首页或主页面为主
2. 覆盖一条关键任务流
3. 补充全局导航与高频组件
4. 默认输出中文 `DESIGN.md`

如果用户没有说明范围，优先聚焦：

1. 首页或主页面
2. 关键任务流
3. 全局导航与高频组件

### 第二步：采集证据

按来源分别提取信息。

#### 来自 Figma

重点采集：

- 页面/Frame 层级
- 组件与变体
- 颜色、字体、阴影、圆角、描边等样式
- Auto Layout 规则、约束、间距节奏
- 命名方式与组件复用关系
- Prototype 连线、跳转、弹层、状态切换

#### 来自网站

重点采集：

- 信息架构与导航层级
- 页面布局与响应式表现
- 关键组件状态：默认、hover、active、focus、disabled、error、loading
- 反馈机制：toast、dialog、skeleton、empty、validation
- 交互动线：入口、主 CTA、返回、筛选、分页、表单提交

#### 来自图片

重点采集：

- 页面区域划分
- 视觉层级与对齐方式
- 颜色倾向、字体风格、图标风格
- 卡片、按钮、输入框、表格、标签等组件外观
- 可见状态与文案语气

### 第三步：归一化为 design-brief.json

不要直接从零散观察写成最终 `DESIGN.md`，而是先整理成结构化证据层：

`design-brief.json`

字段结构见：

- `references/evidence-schema.md`
- `examples/design-brief.example.json`

建议在临时目录中创建该文件，再生成最终文档。

### 第四步：脚本渲染 DESIGN.md

使用渲染器统一生成文档：

```bash
python3 .trae/skills/ui-spec-extractor/scripts/render_design_doc.py \
  --input "<design-brief.json>" \
  --output "<DESIGN.md>"
```

### 第五步：校验交付质量

渲染完成后，必须运行校验器：

```bash
python3 .trae/skills/ui-spec-extractor/scripts/validate_design_doc.py \
  --file "<DESIGN.md>" \
  --mode "<base|rnd-handoff|design-system|competitor-review>"
```

如果校验失败，先修正 `design-brief.json` 或输入证据，再重新渲染，不要把缺章、残留占位符或明显留白直接交付给用户。

## 失败回退策略

当采集受阻时，不要中断在“无法继续”，而是按以下规则回退：

### `Figma` 不可用

- 若 `figma MCP` 不可用、权限不足、文件未共享，明确告诉用户原因
- 先请求用户补充权限、改发可访问链接，或补充截图 / 导出图
- 若用户暂时无法提供权限，则仅基于网站或图片生成文档，并将 `Figma` 相关内容标记为“待确认”

### 网站不可完整访问

- 若页面需要登录、核心区域在 iframe 中、网络受限或交互无法触发，只记录当前可观察内容
- 将不可访问区域、无法验证的状态、受限交互单独列为“访问限制 / 待确认”
- 若有截图或设计稿，可用其补充视觉层证据，但不得伪造真实线上行为

### 图片信息不足

- 静态图无法确认的动态交互、异常流、校验逻辑、响应式切换，一律写为“推断”或“待确认”
- 若关键区域缺失、分辨率过低、状态不全，优先请用户补充更多截图
- 在补图前，先输出可见布局、视觉、组件外观与文案风格，不因信息不全放弃整份文档

### 多来源冲突

- `Figma` 不可用时，不强行推导设计意图，以网站和图片为主
- 网站行为与图片视觉冲突时，优先记录网站行为，并将图片内容作为视觉补充
- 冲突较大时，在文档中增加“来源差异”或“待确认差异”小节

## 中间产物规则

### 临时产物

以下内容属于中间产物，不应作为最终交付：

- 采集笔记
- 浏览器观察记录
- `design-brief.json`
- 调试输出

### 最终产物

最终要交付给用户的是：

- `DESIGN.md`

若用户明确需要，也可以同时附带：

- 原始证据摘要
- 多版本 `DESIGN.md`
- 用于审阅的补充说明文件

## 写作与证据规则

### 证据边界

- 看得见的内容，写成“已观察”
- 合理但未证实的内容，写成“推断”
- 无法确认的内容，写成“待确认”

### 不可编造

以下信息若无法确认，不要虚构：

- 精确字体名称
- 精确 token 名称
- 精确动效时长和贝塞尔曲线
- 精确栅格列数
- 精确断点
- 精确业务规则

### 冲突处理

当不同来源冲突时，使用以下规则：

- 设计意图冲突：`Figma` 优先
- 真实线上行为冲突：网站优先
- 仅静态图可见的局部视觉：图片补充说明

### 输出风格

- 面向设计协作与开发交付，避免空泛形容词堆砌
- 尽量写“规则”而不是“感受”
- 尽量给范围、条件和例外
- 表格优先用于 tokens、组件状态、页面清单、待确认项

## 最低覆盖要求

无论采用哪种输出模式，最终 `DESIGN.md` 至少应覆盖以下三类内容；若确实无法确认，必须明确标注“待确认”，不能直接缺失：

### 响应式

- 是否观察到桌面端 / 移动端 / 窄屏差异
- 主要布局如何在不同宽度下变化
- 导航、表格、卡片、筛选区等关键模块的折叠或重排方式
- 若无法验证真实断点，写“已观察到的变化”而不是臆造精确断点

### 无障碍

- 是否存在可见 `focus` 态或键盘可达线索
- 颜色对比、占位提示、错误提示、表单标签是否存在明显风险
- 关键交互是否依赖纯颜色、纯悬停或仅图标表达
- 无法从静态图确认的语义结构、读屏支持、ARIA 属性，统一列为“待确认”

### 组件表

至少整理一份组件清单表，建议字段包括：

- 组件名称
- 出现场景 / 页面
- 可见状态
- 关键属性 / 变体
- 交互要点
- 来源标记：`Figma` / 网站 / 图片
- 确认级别：`已观察` / `推断` / `待确认`

## 推荐执行命令

### 1. 路由模式

```bash
python3 .trae/skills/ui-spec-extractor/scripts/select_mode.py --intent "根据这个 Figma 链接输出开发可用的 UI 规范"
```

### 2. 生成 DESIGN.md

```bash
python3 .trae/skills/ui-spec-extractor/scripts/render_design_doc.py \
  --input "/tmp/design-brief.json" \
  --output "/path/to/DESIGN.md"
```

### 3. 校验 DESIGN.md

```bash
python3 .trae/skills/ui-spec-extractor/scripts/validate_design_doc.py \
  --file "/path/to/DESIGN.md" \
  --mode "rnd-handoff"
```

## 模板说明

可用模板：

- `templates/DESIGN.base.md`
- `templates/DESIGN.rnd-handoff.md`
- `templates/DESIGN.design-system.md`
- `templates/DESIGN.competitor-review.md`

不要手工复制模板后直接交付。正确方式是：

1. 采集证据
2. 形成 `design-brief.json`
3. 用脚本渲染
4. 用脚本校验
5. 再交付给用户

## 质量门槛

交付前检查：

- 是否明确写出输入来源
- 是否区分“已观察 / 推断 / 待确认”
- 是否覆盖页面、组件、视觉、交互四个核心层面
- 是否覆盖响应式表现，或明确说明无法验证的原因
- 是否覆盖基础无障碍观察，或明确列出待确认项
- 是否包含至少一份可复用的组件清单表
- 是否把模糊描述改写为可执行规则
- 是否避免把不可见内容写成确定事实
- 是否运行过渲染与校验脚本
- 是否真正生成 `DESIGN.md` 文件，而不只是聊天中总结

## 示例触发

- “根据这个 `Figma` 链接生成一份 `DESIGN.md`”
- “分析这个网站的 UI 规范并沉淀成文档”
- “我上传几张页面图，你帮我总结设计系统”
- “把这个后台的交互和样式抽成开发可用的 UI 规范”
- “拆解这个竞品网站，输出一份 UI 分析文档”

## 执行提醒

收到任务后，按这个顺序执行：

1. 判断输入源类型
2. 能用 `figma MCP` 时先读取 `Figma`
3. 对网站观察真实交互
4. 对图片只提炼可见证据
5. 选择输出模式
6. 整理为 `design-brief.json`
7. 生成 `DESIGN.md`
8. 运行校验
9. 在用户工作区交付最终文档
