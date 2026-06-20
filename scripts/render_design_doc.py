#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from typing import Any, Dict, List


TEMPLATE_BY_MODE = {
    "base": "DESIGN.base.md",
    "rnd-handoff": "DESIGN.rnd-handoff.md",
    "design-system": "DESIGN.design-system.md",
    "competitor-review": "DESIGN.competitor-review.md",
}


def ensure_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def text(value: Any, default: str = "待补充") -> str:
    if value is None:
        return default
    if isinstance(value, str):
        return value.strip() or default
    return str(value)


def bullet_block(items: Any, default: str = "- 待补充") -> str:
    rows = ensure_list(items)
    if not rows:
        return default
    result = []
    for item in rows:
        if isinstance(item, dict):
            pairs = [f"{k}: {v}" for k, v in item.items() if v not in (None, "", [], {})]
            result.append(f"- {'；'.join(pairs) if pairs else '待补充'}")
        else:
            result.append(f"- {text(item)}")
    return "\n".join(result)


def md_table(headers: List[str], rows: List[List[str]], empty_message: str = "暂无") -> str:
    if not rows:
        return f"- {empty_message}"
    escaped = []
    for row in rows:
        escaped.append([str(cell).replace("\n", "<br>").replace("|", "\\|") for cell in row])
    header_line = "| " + " | ".join(headers) + " |"
    sep_line = "| " + " | ".join(["---"] * len(headers)) + " |"
    row_lines = ["| " + " | ".join(row) + " |" for row in escaped]
    return "\n".join([header_line, sep_line, *row_lines])


def source_list(sources: Any) -> str:
    rows = ensure_list(sources)
    if not rows:
        return "待补充"
    return "；".join(text(row) for row in rows)


def page_table(data: Dict[str, Any]) -> str:
    pages = ensure_list(data.get("information_architecture", {}).get("pages"))
    rows = []
    for item in pages:
        if isinstance(item, dict):
            rows.append([
                text(item.get("name")),
                text(item.get("role")),
                text(item.get("entry")),
                text(item.get("notes")),
            ])
        else:
            rows.append([text(item), "-", "-", "-"])
    return md_table(["页面/模块", "职责", "入口", "备注"], rows, "未提供页面清单")


def visual_table(items: Any, headers: List[str], key_map: List[str], empty_message: str) -> str:
    rows = []
    for item in ensure_list(items):
        if isinstance(item, dict):
            rows.append([text(item.get(key)) for key in key_map])
        else:
            rows.append([text(item), "-", "-", "-"][: len(headers)])
    return md_table(headers, rows, empty_message)


def components_table(data: Dict[str, Any]) -> str:
    components = ensure_list(data.get("components"))
    rows = []
    for item in components:
        if isinstance(item, dict):
            rows.append([
                text(item.get("name")),
                text(item.get("role")),
                ", ".join(ensure_list(item.get("states"))) or "-",
                text(item.get("reusability"), "-"),
                text(item.get("evidence_status"), "-"),
            ])
        else:
            rows.append([text(item), "-", "-", "-", "-"])
    return md_table(["组件", "角色", "状态", "复用性", "证据"], rows, "未提取组件")


def component_details_block(data: Dict[str, Any]) -> str:
    components = ensure_list(data.get("components"))
    if not components:
        return "- 待补充"

    parts = []
    for item in components:
        if not isinstance(item, dict):
            parts.append(f"### {text(item)}\n- 待补充")
            continue
        parts.append("\n".join([
            f"### {text(item.get('name'))}",
            f"- 用途：{text(item.get('role'), '-')}",
            f"- 结构：{', '.join(ensure_list(item.get('structure'))) or '-'}",
            f"- 状态：{', '.join(ensure_list(item.get('states'))) or '-'}",
            f"- 规则：{'; '.join(ensure_list(item.get('rules'))) or '-'}",
            f"- 复用性：{text(item.get('reusability'), '-')}",
            f"- 证据：{text(item.get('evidence_status'), '-')}",
        ]))
    return "\n\n".join(parts)


def interaction_table(data: Dict[str, Any]) -> str:
    interactions = ensure_list(data.get("interactions"))
    rows = []
    for item in interactions:
        if isinstance(item, dict):
            rows.append([
                text(item.get("name")),
                text(item.get("trigger")),
                text(item.get("feedback")),
                "; ".join(ensure_list(item.get("rules"))) or "-",
                text(item.get("evidence_status"), "-"),
            ])
        else:
            rows.append([text(item), "-", "-", "-", "-"])
    return md_table(["交互", "触发", "反馈", "规则", "证据"], rows, "未提取交互")


def pending_table(data: Dict[str, Any]) -> str:
    pending = ensure_list(data.get("evidence", {}).get("pending"))
    rows = []
    for item in pending:
        if isinstance(item, dict):
            rows.append([
                text(item.get("item")),
                text(item.get("current_judgement")),
                text(item.get("reason")),
                text(item.get("suggestion")),
            ])
        else:
            rows.append([text(item), "待确认", "证据不足", "补充原型、网页或 Figma 验证"])
    return md_table(["项目", "当前判断", "原因", "建议确认方式"], rows, "暂无待确认项")


def token_table(data: Dict[str, Any]) -> str:
    token_groups = data.get("design_tokens", {}) or {}
    rows = []
    for category, items in token_groups.items():
        for item in ensure_list(items):
            if isinstance(item, dict):
                rows.append([
                    category,
                    text(item.get("token")),
                    text(item.get("value")),
                    text(item.get("usage")),
                    text(item.get("evidence_status"), "-"),
                ])
            else:
                rows.append([category, text(item), "-", "-", "-"])
    return md_table(["类别", "Token", "值", "用途", "证据"], rows, "暂无 token 草案")


def benchmark_table(data: Dict[str, Any]) -> str:
    rows = []
    for item in ensure_list(data.get("comparison", {}).get("benchmarks")):
        if isinstance(item, dict):
            rows.append([
                text(item.get("name")),
                text(item.get("focus")),
                text(item.get("notes")),
            ])
        else:
            rows.append([text(item), "-", "-"])
    return md_table(["对象", "关注点", "备注"], rows, "暂无对标对象")


def checklist_block(items: Any, default: str = "- [ ] 待补充") -> str:
    rows = ensure_list(items)
    if not rows:
        return default
    return "\n".join(f"- [ ] {text(item)}" for item in rows)


def fill_template(template: str, mapping: Dict[str, str]) -> str:
    rendered = template
    for key, value in mapping.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", value)
    return rendered


def main() -> None:
    parser = argparse.ArgumentParser(description="根据 design-brief.json 生成 DESIGN.md")
    parser.add_argument("--input", required=True, help="design-brief.json 路径")
    parser.add_argument("--output", required=True, help="输出 DESIGN.md 路径")
    parser.add_argument("--template-root", help="模板目录，默认取脚本上级目录的 templates")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    template_root = Path(args.template_root) if args.template_root else Path(__file__).resolve().parent.parent / "templates"

    with input_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    mode = text(data.get("mode"), "base")
    template_name = TEMPLATE_BY_MODE.get(mode, TEMPLATE_BY_MODE["base"])
    template_path = template_root / template_name
    template = template_path.read_text(encoding="utf-8")

    overview = data.get("overview", {}) or {}
    evidence = data.get("evidence", {}) or {}
    ia = data.get("information_architecture", {}) or {}
    layout = data.get("layout", {}) or {}
    visual = data.get("visual", {}) or {}
    handoff = data.get("handoff", {}) or {}
    comparison = data.get("comparison", {}) or {}

    mapping = {
        "title": text(data.get("title"), "DESIGN"),
        "analysis_object": text(overview.get("analysis_object")),
        "source_list": source_list(overview.get("sources")),
        "scope": text(overview.get("scope")),
        "output_note": text(overview.get("output_note")),
        "observed_block": bullet_block(evidence.get("observed")),
        "inferred_block": bullet_block(evidence.get("inferred")),
        "pending_block": bullet_block(evidence.get("pending")),
        "page_table": page_table(data),
        "navigation_block": bullet_block(ia.get("navigation")),
        "task_flow_block": bullet_block(ia.get("task_flows")),
        "layout_skeleton_block": bullet_block(layout.get("page_skeleton")),
        "grid_block": bullet_block(layout.get("grid")),
        "spacing_block": bullet_block(layout.get("spacing")),
        "colors_table": visual_table(visual.get("colors"), ["Token", "用途", "值", "证据"], ["token", "usage", "value", "evidence_status"], "未提取颜色"),
        "typography_table": visual_table(visual.get("typography"), ["Token", "用途", "值", "证据"], ["token", "usage", "value", "evidence_status"], "未提取字体"),
        "surfaces_table": visual_table(visual.get("surfaces"), ["Token", "用途", "值", "证据"], ["token", "usage", "value", "evidence_status"], "未提取表面规则"),
        "icons_block": bullet_block(visual.get("icons")),
        "components_table": components_table(data),
        "component_details_block": component_details_block(data),
        "interaction_table": interaction_table(data),
        "responsive_block": bullet_block(data.get("responsive")),
        "a11y_block": bullet_block(data.get("accessibility")),
        "pending_table": pending_table(data),
        "appendix_pages": bullet_block(ia.get("pages")),
        "appendix_components": bullet_block(data.get("components")),
        "token_table": token_table(data),
        "engineering_notes": bullet_block(handoff.get("engineering_notes")),
        "handoff_checklist": checklist_block(handoff.get("handoff_checklist")),
        "token_rules": bullet_block(data.get("token_rules"), "- 命名、复用与变体规则待补充"),
        "benchmark_table": benchmark_table(data),
        "borrow_block": bullet_block(comparison.get("borrow")),
        "avoid_block": bullet_block(comparison.get("avoid")),
        "differentiation_block": bullet_block(comparison.get("differentiation")),
    }

    rendered = fill_template(template, mapping)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered.strip() + "\n", encoding="utf-8")
    print(f"Generated {output_path}")


if __name__ == "__main__":
    main()
