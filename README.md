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

不要虚构：

- 精确字体名称
- 精确 token 名称
- 精确动效时长和贝塞尔曲线
- 精确断点
- 精确业务规则

## 推荐触发语句

- “根据这个 Figma 链接生成一份 DESIGN.md”
- “分析这个网站的 UI 规范并沉淀成文档”
- “我上传几张页面图，你帮我总结设计系统”
- “把这个后台的交互和样式抽成开发可用的 UI 规范”
- “拆解这个竞品网站，输出一份 UI 分析文档”

## License

MIT
