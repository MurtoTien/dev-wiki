"""桌面文件查询的通用辅助工具方法（路径安全校验、大小格式化、条目构建）。"""

from __future__ import annotations

import os
import stat
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def get_desktop_dir() -> Path:
    """获取桌面目录路径。支持通过 DESKTOP_DIR 环境变量覆盖。"""
    env_dir = os.environ.get("DESKTOP_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    return (Path.home() / "Desktop").resolve()


def resolve_desktop_path(relative_path: str = "") -> Path:
    """将相对路径安全解析到桌面目录内，防止路径穿越。"""
    desktop_root = get_desktop_dir()
    cleaned = relative_path.strip()
    if not cleaned or cleaned in (".", "./"):
        return desktop_root

    candidate = Path(cleaned)
    if candidate.is_absolute():
        raise ValueError("仅允许传入相对于桌面目录的路径，禁止使用绝对路径。")

    resolved = (desktop_root / candidate).resolve()
    if not resolved.is_relative_to(desktop_root):
        raise ValueError("安全拦截：目标路径超出桌面目录范围。")

    return resolved


def format_size(size_bytes: int | None) -> str | None:
    """将字节数格式化为可读字符串。"""
    if size_bytes is None:
        return None
    size = float(size_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024.0 or unit == "TB":
            return f"{int(size)} {unit}" if unit == "B" else f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size_bytes} B"


def build_entry(path: Path, desktop_root: Path) -> dict[str, Any]:
    """构建单个文件或文件夹的摘要信息。"""
    rel_path = path.relative_to(desktop_root).as_posix()
    is_symlink = path.is_symlink()

    try:
        st = path.lstat() if is_symlink else path.stat()
    except OSError as exc:
        return {"name": path.name, "relative_path": rel_path, "error": str(exc)}

    if is_symlink:
        entry_type = "symlink"
    elif stat.S_ISDIR(st.st_mode):
        entry_type = "directory"
    elif stat.S_ISREG(st.st_mode):
        entry_type = "file"
    else:
        entry_type = "other"

    size_bytes = st.st_size if entry_type == "file" else None
    modified_at = (
        datetime.fromtimestamp(st.st_mtime, tz=timezone.utc)
        .astimezone()
        .isoformat(timespec="seconds")
    )

    return {
        "name": path.name,
        "relative_path": rel_path,
        "type": entry_type,
        "size_bytes": size_bytes,
        "size_human": format_size(size_bytes),
        "modified_at": modified_at,
    }
