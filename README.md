# ui-spec-extractor

用于从 `Figma` 链接、网站地址或图片中提取界面结构、视觉样式、组件规则与交互行为，并生成结构化的 `DESIGN.md`。

## 适用场景

适合以下任务：

- 根据 `Figma` 链接整理 UI 规范
- 分析网站并沉淀设计规范
- 根据截图总结样式与交互
- 提炼组件规范、页面规范、设计 tokens、交互规则
- 输出研发可用的 design handoff 文档
- 做竞品 UI 拆解或设计系统草案

不适合：

- 只想复刻页面代码
- 只做主观设计点评
- 只编辑单张图片

## 核心能力

- 支持 `Figma` / 网站 / 图片三类输入
- 支持 `base`、`rnd-handoff`、`design-system`、`competitor-review` 四种输出模式
- 强制区分 `已观察`、`推断`、`待确认`
- 提供 `design-brief.json -> DESIGN.md` 的结构化生成流程
- 附带模式路由、文档渲染、文档校验脚本
- 缺失关键信息时先澄清，再开始证据采集
- 采集受阻时提供回退策略，而不是直接中断
- 默认要求覆盖响应式、无障碍与组件清单表

## 目录结构

```text
ui-spec-extractor/
├── SKILL.md
├── README.md
├── LICENSE
├── .gitignore
├── examples/
│   └── design-brief.example.json
├── references/
│   ├── evidence-schema.md
│   └── output-modes.md
├── scripts/
│   ├── render_design_doc.py
│   ├── select_mode.py
│   └── validate_design_doc.py
└── templates/
    ├── DESIGN.base.md
    ├── DESIGN.competitor-review.md
    ├── DESIGN.design-system.md
    └── DESIGN.rnd-handoff.md
```

## 安装方式

### 项目级安装

将本仓库复制到目标项目的 `.trae/skills/ui-spec-extractor/` 目录下。

### 全局安装

将本仓库复制到：

```bash
~/.trae-cn/skills/ui-spec-extractor
```

安装完成后，重启或新开一个 TRAE 会话再使用。

## 依赖与前提

### Figma

如果输入是 `Figma` 链接，必须保证当前会话已启用 `figma MCP`，否则 Skill 不应凭链接文本猜测设计内容。

### 网站

如果输入是网站地址，需要具备浏览器能力来观察真实页面结构和交互状态。

### Python

脚本部分需要 `python3`：

```bash
python3 --version
```

## 用法

### 1. 选择模式

```bash
python3 scripts/select_mode.py --intent "根据这个 Figma 链接输出开发可用的 UI 规范"
```

### 2. 准备结构化证据

参考：

- `references/evidence-schema.md`
- `examples/design-brief.example.json`

### 3. 生成 DESIGN.md

```bash
python3 scripts/render_design_doc.py \
  --input "/path/to/design-brief.json" \
  --output "/path/to/DESIGN.md"
```

### 4. 校验 DESIGN.md

```bash
python3 scripts/validate_design_doc.py \
  --file "/path/to/DESIGN.md" \
  --mode "base"
```

## 缺失信息先问

当以下信息不明确时，建议先向用户确认，再开始正式提取：

- 分析范围：全站 / 单页 / 若干页面 / 单条流程 / 单个组件库
- 输出用途：研发交付 / 设计系统 / 竞品拆解 / 通用规范
- 最终产物：仅 `DESIGN.md`，还是附页面清单、组件表、证据摘要
- 文档语言：中文 / 英文 / 双语

若暂时无法确认，可默认聚焦首页、关键任务流、全局导航与高频组件，并在文档中写明假设。

## 输出模式

### `base`

通用 UI 规范文档。

### `rnd-handoff`

偏研发交付，强调组件状态、交互规则、边界条件与待确认项。

### `design-system`

偏设计系统沉淀，强调 tokens、复用规则、组件族与命名建议。

### `competitor-review`

偏竞品 UI 拆解，强调可借鉴点、不建议照搬点与差异化建议。

## 使用原则

- 看到的内容写成 `已观察`
- 合理但未证实的内容写成 `推断`
- 无法确认的内容写成 `待确认`

### 失败回退策略

- `Figma` 不可访问：提示用户补权限、改发可访问链接，或补充截图；暂时无法访问时，将 `Figma` 相关信息记为 `待确认`
- 网站不可完整访问：只记录当前可观察内容，并把登录区、iframe 区域、无法触发的交互列为限制项
- 图片信息不足：先输出可见布局、视觉与组件外观，动态交互和异常流统一写成 `推断` 或 `待确认`
- 多来源冲突：优先记录网站真实行为，将图片作为视觉补充；必要时单列“来源差异”

不要虚构：

- 精确字体名称
- 精确 token 名称
- 精确动效时长和贝塞尔曲线
- 精确断点
- 精确业务规则

## 最低覆盖要求

最终 `DESIGN.md` 至少应覆盖以下内容：

- 响应式：记录已观察到的布局变化、导航折叠、模块重排；若无法确认真实断点，不要臆造数值
- 无障碍：检查 `focus` 态、颜色对比、错误提示、是否依赖纯颜色或纯悬停表达；无法验证的语义支持写成 `待确认`
- 组件表：至少输出一份组件清单，包含组件名称、出现场景、可见状态、关键属性或变体、交互要点、来源、确认级别

## 推荐触发语句

- “根据这个 Figma 链接生成一份 DESIGN.md”
- “分析这个网站的 UI 规范并沉淀成文档”
- “我上传几张页面图，你帮我总结设计系统”
- “把这个后台的交互和样式抽成开发可用的 UI 规范”
- “拆解这个竞品网站，输出一份 UI 分析文档”

## License

MIT
