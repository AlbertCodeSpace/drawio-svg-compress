"""控制台统计输出。"""

from __future__ import annotations

from .utils import human_size, saved_percent


def print_file(name: str, before: int, after: int) -> None:
    """打印单个文件的压缩结果。"""
    pct = saved_percent(before, after)
    print(f"✓ {name}  {human_size(before)} → {human_size(after)}  (-{pct}%)")


def print_summary(ok: int, failed: int, total_before: int, total_after: int) -> None:
    """打印汇总行。"""
    pct = saved_percent(total_before, total_after)
    print("—" * 48)
    line = f"完成：{ok} 个成功"
    if failed:
        line += f"，{failed} 个失败"
    line += f"  总体 {human_size(total_before)} → {human_size(total_after)}  (-{pct}%)"
    print(line)
