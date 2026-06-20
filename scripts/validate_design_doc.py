#!/usr/bin/env python3
import argparse
from pathlib import Path


REQUIRED_HEADINGS = {
    "base": [
        "## 1. 概览",
        "## 2. 来源说明",
        "## 3. 信息架构",
        "## 5. 视觉规范",
        "## 6. 组件规范",
        "## 7. 交互规范",
    ],
    "rnd-handoff": [
        "## 1. 交付概览",
        "## 2. 证据边界",
        "## 5. 组件交付规范",
        "## 6. 交互与状态",
        "## 7. 研发说明",
        "## 10. 交付检查",
    ],
    "design-system": [
        "## 1. 设计系统概览",
        "## 4. Token 草案",
        "## 5. 视觉系统",
        "## 6. 组件体系",
        "## 8. 复用与命名建议",
    ],
    "competitor-review": [
        "## 1. 拆解概览",
        "## 4. 视觉风格拆解",
        "## 5. 组件与交互拆解",
        "## 6. 对标结论",
    ],
}


def main() -> None:
    parser = argparse.ArgumentParser(description="校验 DESIGN.md 的章节与占位符")
    parser.add_argument("--file", required=True, help="DESIGN.md 路径")
    parser.add_argument("--mode", default="base", help="输出模式")
    args = parser.parse_args()

    content = Path(args.file).read_text(encoding="utf-8")
    issues = []

    if "{{" in content or "}}" in content:
        issues.append("存在未替换的模板占位符")

    for keyword in ["已观察", "推断", "待确认"]:
        if keyword not in content:
            issues.append(f"缺少证据边界标记：{keyword}")

    for heading in REQUIRED_HEADINGS.get(args.mode, REQUIRED_HEADINGS["base"]):
        if heading not in content:
            issues.append(f"缺少必需章节：{heading}")

    if "待补充" in content:
        issues.append("文档中仍包含“待补充”，请确认是否接受该留白")

    if len(content.strip()) < 400:
        issues.append("文档内容过短，可能未成功生成")

    if issues:
        print("VALIDATION_FAILED")
        for issue in issues:
            print(f"- {issue}")
        raise SystemExit(1)

    print("VALIDATION_PASSED")


if __name__ == "__main__":
    main()
