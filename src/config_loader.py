"""读取 JSON 配置文件，提供压缩选项的默认值。

配置是可选的：文件不存在时用内置默认值。命令行参数会覆盖配置里的对应项。
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

DEFAULT_CONFIG_PATH = "config/config.json"

# 配置文件里的键 -> Config 字段名
_KEY_MAP = {
    "input": "input_dir",
    "output": "output_dir",
    "strip_png_fallback": "strip_png_fallback",
    "keep_content": "keep_content",
}


@dataclass
class Config:
    """压缩选项与输入输出目录。"""

    input_dir: str = "input"
    output_dir: str = "output"
    strip_png_fallback: bool = True   # 删除 <switch> 里的 PNG 位图回退
    keep_content: bool = False        # 保留内嵌的 mxGraph 源


def load_config(path: Path | str = DEFAULT_CONFIG_PATH) -> Config:
    """从 JSON 文件读取配置；文件不存在时返回内置默认值。

    抛出 ``json.JSONDecodeError`` 当文件存在但不是合法 JSON。
    """
    cfg = Config()
    path = Path(path)
    if not path.exists():
        return cfg

    data = json.loads(path.read_text(encoding="utf-8"))
    for key, field_name in _KEY_MAP.items():
        if key in data:
            setattr(cfg, field_name, data[key])
    return cfg
