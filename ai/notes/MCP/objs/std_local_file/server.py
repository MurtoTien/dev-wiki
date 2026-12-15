"""std_local_file: 标准 Python MCP Server 入口（Stdio 传输）。"""

from __future__ import annotations

import json
import logging
import sys
from typing import Any

from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

from desktop_tools import build_entry, get_desktop_dir, resolve_desktop_path

# MCP Stdio 规范：所有日志必须输出到 stderr，严禁污染 stdout 的 JSON-RPC 报文流。
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("std_local_file")

# 1. 创建 MCP Server 实例（处理 initialize / server/discover 等协议握手与能力声明）
mcp = MCPServer(
    name="std_local_file",
    version="0.1.0",
    instructions="提供本地桌面（~/Desktop）文件与文件夹列表的只读查询工具。",
)


# 2. 定义并注册 Tool（处理 tools/list 与 tools/call）
@mcp.tool(
    title="列出桌面文件",
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        idempotentHint=True,
        openWorldHint=False,
    ),
)
def list_desktop_files(
    subpath: str = "",
    include_hidden: bool = False,
) -> str:
    """查询本地桌面（~/Desktop）的文件和文件夹列表。

    Args:
        subpath: 桌面下的相对子目录路径，留空表示查询桌面根目录。
        include_hidden: 是否包含隐藏文件/目录（如 .DS_Store），默认 False。
    """
    desktop_root = get_desktop_dir()
    try:
        target_dir = resolve_desktop_path(subpath)
    except ValueError as exc:
        return json.dumps({"error": str(exc)}, ensure_ascii=False, indent=2)

    if not target_dir.exists():
        return json.dumps({"error": f"目录不存在：{subpath or 'Desktop'}"}, ensure_ascii=False, indent=2)
    if not target_dir.is_dir():
        return json.dumps({"error": f"目标不是目录：{subpath}"}, ensure_ascii=False, indent=2)

    items: list[dict[str, Any]] = []
    try:
        children = sorted(
            target_dir.iterdir(),
            key=lambda p: (not p.is_dir(), p.name.lower()),
        )
        for child in children:
            if not include_hidden and child.name.startswith("."):
                continue
            items.append(build_entry(child, desktop_root))
    except PermissionError as exc:
        logger.warning("读取桌面目录权限不足: %s", exc)
        return json.dumps(
            {
                "error": (
                    f"没有权限读取桌面目录（{target_dir}）。"
                    "请在 macOS「系统设置 -> 隐私与安全性 -> 文件与文件夹」中授予访问桌面的权限。"
                )
            },
            ensure_ascii=False,
            indent=2,
        )

    logger.info("list_desktop_files subpath=%r count=%d", subpath, len(items))
    return json.dumps(
        {
            "desktop_root": str(desktop_root),
            "subpath": subpath or ".",
            "count": len(items),
            "items": items,
        },
        ensure_ascii=False,
        indent=2,
    )


# 3. 定义并注册 Resource（处理 resources/list 与 resources/read）
@mcp.resource(
    "desktop://files",
    name="desktop_files",
    title="桌面文件清单",
    description="以只读 JSON 形式提供本地桌面根目录的文件与文件夹列表。",
    mime_type="application/json",
)
def desktop_files_resource() -> str:
    """将桌面根目录文件列表作为只读资源暴露给上下文。"""
    return list_desktop_files()


# 4. 定义并注册 Prompt（处理 prompts/list 与 prompts/get）
@mcp.prompt(
    title="整理桌面建议",
    description="生成一段让 AI 分析并给出桌面文件分类与清理建议的提示词模板。",
)
def clean_desktop(days: int = 30) -> str:
    """生成桌面文件整理与清理建议的提示词。

    Args:
        days: 超过多少天未修改的文件需要重点标注，默认 30 天。
    """
    return (
        f"请先调用 list_desktop_files 查看我本地桌面（~/Desktop）的文件列表，"
        f"然后按【文档 / 图片 / 安装包 / 其他】分类整理成 Markdown 表格，"
        f"重点标出超过 {days} 天未修改或占用空间较大的文件，"
        f"最后给出一份归档与清理建议清单（仅给建议，不要执行任何删除操作）。"
    )


def main() -> None:
    """5. 以标准 Stdio 传输模式启动 MCP Server。"""
    logger.info("Starting std_local_file MCP server (stdio)...")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
