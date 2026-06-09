"""命令行入口：读配置、合并参数，扫描 input 压缩到 output。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .compressor import optimize
from .config_loader import DEFAULT_CONFIG_PATH, load_config
from .reporter import print_file, print_summary
from .scanner import scan_svgs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="drawio-svg-compress",
        description="压缩 drawio 导出的 SVG，保留明暗主题。",
    )
    parser.add_argument("--input", default=None, help="原始 SVG 目录（默认读 config，否则 input）")
    parser.add_argument("--output", default=None, help="输出目录（默认读 config，否则 output）")
    parser.add_argument(
        "--config", default=DEFAULT_CONFIG_PATH, help=f"配置文件路径（默认 {DEFAULT_CONFIG_PATH}）"
    )
    # 这两个开关默认值设成 None，用来区分「用户没传」和「用户显式开启」：
    # 没传 -> 用配置文件的值；传了 -> 覆盖配置。
    parser.add_argument(
        "--keep-png-fallback",
        action="store_true",
        default=None,
        help="保留 PNG 位图回退（覆盖配置；配置默认删除）",
    )
    parser.add_argument(
        "--keep-content",
        action="store_true",
        default=None,
        help="保留内嵌 mxGraph 源（覆盖配置；配置默认删除）",
    )
    parser.add_argument(
        "--version", action="version", version=f"drawio-svg-compress v{__version__}"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    base = Path.cwd()

    # 1. 读配置，再用命令行参数覆盖
    cfg = load_config((base / args.config).resolve())
    if args.input is not None:
        cfg.input_dir = args.input
    if args.output is not None:
        cfg.output_dir = args.output
    if args.keep_png_fallback is not None:
        cfg.strip_png_fallback = not args.keep_png_fallback
    if args.keep_content is not None:
        cfg.keep_content = args.keep_content

    input_dir = (base / cfg.input_dir).resolve()
    output_dir = (base / cfg.output_dir).resolve()

    # 2. 扫描输入
    try:
        files = scan_svgs(input_dir)
    except FileNotFoundError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 1
    if not files:
        print(f"[错误] {input_dir} 下没有 .svg 文件。", file=sys.stderr)
        return 1

    # 3. 逐个压缩
    output_dir.mkdir(parents=True, exist_ok=True)
    opts = {"strip_png_fallback": cfg.strip_png_fallback, "keep_content": cfg.keep_content}
    total_before = total_after = ok = failed = 0
    for src in files:
        dst = output_dir / src.relative_to(input_dir)
        try:
            text = src.read_text(encoding="utf-8")
            before = len(text.encode("utf-8"))
            out = optimize(text, **opts)
            after = len(out.encode("utf-8"))
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(out, encoding="utf-8")
        except Exception as exc:  # noqa: BLE001 — 单文件失败不阻断其余
            failed += 1
            print(f"✗ {src.name}  压缩失败：{exc}", file=sys.stderr)
            continue
        print_file(src.name, before, after)
        total_before += before
        total_after += after
        ok += 1

    print_summary(ok, failed, total_before, total_after)
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
