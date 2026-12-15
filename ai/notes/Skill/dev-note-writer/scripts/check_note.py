#!/usr/bin/env python3
"""校验 Markdown 技术笔记是否符合 dev-wiki 基本格式规范。"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def check_markdown(file_path: Path) -> list[str]:
    if not file_path.exists():
        return [f"文件不存在：{file_path}"]

    lines = file_path.read_text(encoding="utf-8").splitlines()
    errors: list[str] = []

    h1_count = 0
    last_heading_level = 0
    in_code_block = False

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()

        # 1. 检查代码块围栏与语言标识
        if stripped.startswith("```"):
            if not in_code_block:
                lang = stripped[3:].strip()
                if not lang:
                    errors.append(f"第 {idx} 行：代码块未指定语言标识（例如 ```python 或 ```text）。")
                in_code_block = True
            else:
                in_code_block = False
            continue

        if in_code_block:
            continue

        # 2. 检查标题层级
        heading_match = re.match(r"^(#{1,6})\s+\S", line)
        if heading_match:
            level = len(heading_match.group(1))
            if level == 1:
                h1_count += 1
            if last_heading_level > 0 and level > last_heading_level + 1:
                errors.append(
                    f"第 {idx} 行：标题层级跳级（从 H{last_heading_level} 直接跳到 H{level}）。"
                )
            last_heading_level = level

        # 3. 检查空链接
        if re.search(r"\[[^\]]*\]\(\s*\)", line):
            errors.append(f"第 {idx} 行：存在空的 Markdown 链接 `[]()`。")

    if in_code_block:
        errors.append("存在未闭合的代码块围栏（```）。")
    if h1_count == 0:
        errors.append("缺少一级标题（# 标题）。")
    elif h1_count > 1:
        errors.append(f"一级标题过多（共 {h1_count} 个），每篇笔记应仅有 1 个一级标题。")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("用法: python3 check_note.py <markdown_file_path>", file=sys.stderr)
        return 2

    target = Path(sys.argv[1])
    errors = check_markdown(target)
    if errors:
        print(f"FAIL ({len(errors)} 个问题) - {target}")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"PASS - {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
