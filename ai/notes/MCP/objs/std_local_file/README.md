# std_local_file

基于官方 Python MCP SDK（`mcp>=2.0.0`，`MCPServer`）实现的极简标准 **Stdio MCP Server**，用于只读查询本地桌面（`~/Desktop`）的文件和文件夹列表。

## 目录结构

- `server.py`：MCP Server 初始化、工具注册与 Stdio 启动逻辑
- `desktop_tools.py`：桌面文件列表查询与路径安全校验实现
- `pyproject.toml`：基于 `uv` 的依赖配置

## 提供的能力（MCP 三大原语）

- **Tool**：`list_desktop_files(subpath="", include_hidden=False)` — 查询桌面文件与文件夹列表
- **Resource**：`desktop://files` — 以只读 JSON 资源提供桌面根目录文件清单
- **Prompt**：`clean_desktop(days=30)` — 生成「桌面分类与清理建议」提示词模板

## 本地运行

```bash
cd /Users/murto/me/work/docs/dev-wiki/ai/notes/MCP/objs/std_local_file

# 安装依赖
uv sync --python 3.12

# 以 Stdio 模式启动（通常由 MCP Host 拉起）
uv run server.py
```

## 在 MCP Host 中接入配置

```json
{
  "mcpServers": {
    "std_local_file": {
      "command": "uv",
      "args": [
        "--directory",
        "/Users/murto/me/work/docs/dev-wiki/ai/notes/MCP/objs/std_local_file",
        "run",
        "server.py"
      ]
    }
  }
}
```

> 提示：在 macOS 上首次访问 `~/Desktop` 时，如果提示权限不足，请在「系统设置 -> 隐私与安全性 -> 文件与文件夹」中为对应宿主应用或终端授予「桌面文件夹」访问权限。
