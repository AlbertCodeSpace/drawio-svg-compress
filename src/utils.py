"""通用工具。"""

from __future__ import annotations


def human_size(num_bytes: int) -> str:
    """把字节数格式化成人类可读的字符串，例如 ``103.5 KB``。"""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def saved_percent(before: int, after: int) -> float:
    """节省比例（百分比，保留一位）。before 为 0 时返回 0。"""
    if before <= 0:
        return 0.0
    return round((1 - after / before) * 100, 1)
