# drawio-svg-compress

压缩 drawio（draw.io / diagrams.net）导出的 SVG，保留明暗主题。零依赖，只用 Python 标准库，`python run.py` 直接跑。

drawio 导出的 SVG 体积偏大，主要是两块用不到的东西：内嵌的可编辑源，和给老渲染器准备的 PNG 位图。删掉后通常能压到原来的 1/3 ~ 1/5。仓库自带的例子里，一张 104 KB 的图压到 21 KB，省了约 80%。

## 原理

体积主要来自两处，通用 SVG 优化器一般不敢动它们，因为动错会破坏主题或丢文字：

1. 根 `<svg>` 的 `content` 属性，内嵌了一份可再编辑的 mxGraph XML 源，纯展示用不到。
2. 文字标签的 PNG 位图回退。drawio 把文字包进 `<switch>`，浏览器渲染 `<foreignObject>` 里的 HTML 文字，只有不支持 foreignObject 的渲染器才用同级的 `<image>`（base64 PNG）。这些 PNG 常占一半以上体积，浏览器里却不显示。

脚本用字符串替换直接删这两样，不重新解析、序列化 XML，所以没动到的部分（`<style>`、内联 `style`、`id`/`class`、`foreignObject` 里的 HTML 文字）保持原样，主题切换（`@media prefers-color-scheme` / `light-dark()`）不受影响。

## 用法

把要压缩的 `.svg` 放进 `input/`，运行：

```bash
python run.py
```

压缩结果写到 `output/`，保留 `input/` 下的子目录结构。也可以临时指定目录：

```bash
python run.py --input 某目录 --output 另一目录
```

## 配置

默认行为放在 `config/config.json` 里：

```json
{
  "input": "input",
  "output": "output",
  "strip_png_fallback": true,
  "keep_content": false
}
```

| 键 | 默认 | 说明 |
|---|---|---|
| `input` | `input` | 原始 SVG 目录 |
| `output` | `output` | 输出目录 |
| `strip_png_fallback` | `true` | 删除 `<switch>` 里的 PNG 位图回退 |
| `keep_content` | `false` | 保留内嵌的 mxGraph 源，方便日后用 drawio 再编辑 |

命令行参数会覆盖配置文件里的对应项：

```bash
python run.py --keep-png-fallback   # 本次保留 PNG 回退
python run.py --keep-content        # 本次保留内嵌源
python run.py --config 别的/config.json
```

关于 `strip_png_fallback`：默认删除，适合浏览器和网页。删掉后，在不支持 `foreignObject` 的渲染器（Inkscape、部分 SVG 转 PDF/PNG 工具、邮件客户端）里文字会消失，需要跨工具或打印时把它设为 `false`，或加 `--keep-png-fallback`。

## 目录结构

```
drawio-svg-compress/
├─ input/             原始 SVG
├─ output/            压缩产物
├─ config/
│  └─ config.json     默认配置
├─ src/
│  ├─ main.py         命令行入口：读配置、扫描、压缩、统计
│  ├─ config_loader.py 读取 JSON 配置
│  ├─ scanner.py      扫描 input 下的 .svg
│  ├─ compressor.py   核心 optimize() 压缩逻辑
│  ├─ reporter.py     控制台统计输出
│  └─ utils.py        体积格式化、百分比
├─ tests/             单元测试
├─ run.py             运行入口，等价于 python -m src.main
└─ README.md
```

当库用：

```python
from src.compressor import optimize
out = optimize(svg_text, strip_png_fallback=True)
```

## 测试

```bash
python tests/test_basic.py
# 装了 pytest 的话
pip install pytest && pytest
```

## License

[MIT](./LICENSE)
