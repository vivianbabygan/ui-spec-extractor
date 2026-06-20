#!/usr/bin/env python3
import argparse
import json
from typing import Any, Iterable


def flatten_strings(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return " ".join(flatten_strings(v) for v in value.values())
    if isinstance(value, list):
        return " ".join(flatten_strings(v) for v in value)
    return str(value)


def detect_mode(texts: Iterable[str]) -> str:
    text = " ".join(t.lower() for t in texts if t).lower()

    design_system_keywords = [
        "design system", "设计系统", "token", "tokens", "组件库", "变量", "variables",
        "style", "styles", "组件规范", "规范沉淀", "variant", "variants"
    ]
    rnd_keywords = [
        "handoff", "研发", "开发", "前端", "落地", "engineering", "implementation",
        "交付", "开发规范", "测试", "状态矩阵"
    ]
    competitor_keywords = [
        "竞品", "对标", "拆解", "借鉴", "差异化", "competitor", "benchmark",
        "review", "竞对"
    ]

    if any(keyword in text for keyword in design_system_keywords):
        return "design-system"
    if any(keyword in text for keyword in rnd_keywords):
        return "rnd-handoff"
    if any(keyword in text for keyword in competitor_keywords):
        return "competitor-review"
    return "base"


def main() -> None:
    parser = argparse.ArgumentParser(description="根据意图与输入来源选择 UI 规范输出模式")
    parser.add_argument("--intent", default="", help="用户意图或任务描述")
    parser.add_argument("--input-json", help="可选，design-brief.json 或类似结构化文件")
    args = parser.parse_args()

    texts = [args.intent]
    if args.input_json:
        with open(args.input_json, "r", encoding="utf-8") as f:
            data = json.load(f)
        texts.append(flatten_strings(data))

    print(detect_mode(texts))


if __name__ == "__main__":
    main()
