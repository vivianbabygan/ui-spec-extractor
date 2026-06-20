# 证据结构

本 Skill 的专业化输出依赖一个中间输入文件，建议命名为 `design-brief.json`。

它不是最终交付物，而是生成 `DESIGN.md` 的结构化证据层。

## 目标

使用 `design-brief.json` 的目的：

- 让证据和结论分离
- 让 `DESIGN.md` 输出稳定
- 降低“临场发挥”造成的格式漂移
- 让后续二次生成、审校、合并来源更容易

## 顶层字段

```json
{
  "title": "项目或页面名称",
  "mode": "base | rnd-handoff | design-system | competitor-review",
  "overview": {
    "analysis_object": "分析对象",
    "sources": ["Figma: ...", "Website: ...", "Image: ..."],
    "scope": "分析范围",
    "output_note": "补充说明"
  },
  "evidence": {
    "observed": [],
    "inferred": [],
    "pending": []
  },
  "information_architecture": {
    "pages": [],
    "navigation": [],
    "task_flows": []
  },
  "layout": {
    "page_skeleton": [],
    "grid": [],
    "spacing": []
  },
  "visual": {
    "colors": [],
    "typography": [],
    "surfaces": [],
    "icons": []
  },
  "components": [],
  "interactions": [],
  "responsive": [],
  "accessibility": [],
  "design_tokens": {
    "color": [],
    "spacing": [],
    "radius": [],
    "shadow": [],
    "typography": []
  },
  "comparison": {
    "benchmarks": [],
    "borrow": [],
    "avoid": [],
    "differentiation": []
  },
  "handoff": {
    "engineering_notes": [],
    "handoff_checklist": []
  }
}
```

## 字段说明

### overview

- `analysis_object`: 产品、页面或流程名
- `sources`: 输入来源列表
- `scope`: 本次分析边界
- `output_note`: 对文档口径的说明

### evidence

- `observed`: 明确看到或实际验证到的事实
- `inferred`: 基于结构、样式或交互推断出的内容
- `pending`: 当前不能确认、需要补充验证的内容

### information_architecture.pages

推荐字段：

```json
{
  "name": "页面名",
  "role": "页面职责",
  "entry": "入口",
  "notes": "备注"
}
```

### visual.colors

推荐字段：

```json
{
  "token": "color-primary",
  "usage": "主按钮 / 主链接 / 强调标签",
  "value": "#4F46E5",
  "evidence_status": "已观察"
}
```

### components

推荐字段：

```json
{
  "name": "Primary Button",
  "role": "主 CTA",
  "structure": ["文本", "可选图标"],
  "states": ["default", "hover", "active", "disabled", "loading"],
  "rules": ["同一区域只保留一个主按钮", "loading 时宽度不跳变"],
  "reusability": "高",
  "evidence_status": "已观察"
}
```

### interactions

推荐字段：

```json
{
  "name": "表单提交",
  "trigger": "点击提交按钮",
  "feedback": "按钮 loading + 成功 toast",
  "rules": ["校验失败时聚焦到首个错误字段"],
  "evidence_status": "推断"
}
```

### comparison

仅在 `competitor-review` 模式重点使用：

- `benchmarks`: 对标页面、产品或模块
- `borrow`: 可借鉴点
- `avoid`: 不建议照搬点
- `differentiation`: 差异化机会

### handoff

仅在 `rnd-handoff` 模式重点使用：

- `engineering_notes`: 给研发或 AI 编码时的注意事项
- `handoff_checklist`: 是否缺尺寸、缺状态、缺规则、缺异常流程等

## 最低完备要求

生成 `DESIGN.md` 之前，至少应保证：

1. `title`
2. `mode`
3. `overview.analysis_object`
4. `overview.sources`
5. `evidence.observed / inferred / pending`
6. `components` 或 `visual` 至少有一个非空

## 推荐流程

1. 先用 `Figma MCP` / 浏览器 / 图片阅读提取事实
2. 将事实整理为 `design-brief.json`
3. 运行渲染脚本生成 `DESIGN.md`
4. 运行校验脚本检查缺失与占位符
5. 再把最终文档给用户
