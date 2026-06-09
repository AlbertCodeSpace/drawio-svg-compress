"""扫描 input 目录下的 SVG 文件。"""

from __future__ import annotations

from pathlib import Path


def scan_svgs(input_dir: Path) -> list[Path]:
    """递归返回 input 目录下所有 .svg 文件（按路径排序）。

    抛出 ``FileNotFoundError`` 当目录不存在。返回空列表表示没有文件，
    由调用方决定是否终止运行。
    """
    input_dir = Path(input_dir)
    if not input_dir.exists():
        raise FileNotFoundError(f"input 目录不存在: {input_dir}")
    return sorted(p for p in input_dir.rglob("*.svg") if p.is_file())
