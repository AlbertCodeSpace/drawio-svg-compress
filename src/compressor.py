"""drawio SVG 压缩的核心逻辑。零依赖，只用标准库。

drawio 导出的 SVG 里有两块占体积的内容，删掉后通常能压到原来的 1/3 ~ 1/5：

1. 根 <svg> 的 content 属性：内嵌了一份可再编辑的 mxGraph XML 源，纯展示用不到。
2. 文字标签的 PNG 位图回退：drawio 把文字包进 <switch>，浏览器渲染 <foreignObject>
   里的 HTML 文字，只有不支持 foreignObject 的渲染器才会用同级的 <image>（base64 PNG）。
   这些 PNG 常占一半以上体积，但浏览器里不显示。

实现上用字符串替换直接删，不重新解析、序列化 XML。这样没动到的部分（<style>、内联
style、id/class、foreignObject 里的 HTML 文字）保持原样，主题切换不受影响。drawio
导出格式规整，这种做法足够可靠。
"""

from __future__ import annotations

import re

# XML 属性值用 " 界定，内部不会出现裸 "（drawio 把内嵌 XML 里的引号写成 &quot;），
# 所以 content="[^"]*" 能精确匹配整段值，不会误截。
_RE_CONTENT = re.compile(r'\s+content="[^"]*"')
_RE_SWITCH = re.compile(r"<switch\b.*?</switch>", re.DOTALL)
# <image .../> 是自闭合空元素；base64 字母表不含 '>'，故 [^>]* 不会越界。
_RE_IMAGE = re.compile(r"<image\b[^>]*?/>")
# 顶部样板：XML 声明 / "Do not edit" 注释 / DOCTYPE，纯展示无用，可以删。
_RE_XML_DECL = re.compile(r"<\?xml[^>]*\?>\s*")
_RE_COMMENT = re.compile(r"<!--.*?-->\s*", re.DOTALL)
_RE_DOCTYPE = re.compile(r"<!DOCTYPE[^>]*>\s*")


def optimize(svg: str, *, strip_png_fallback: bool = True, keep_content: bool = False) -> str:
    """压缩一份 drawio SVG 文本，返回压缩后的文本。

    Args:
        svg: SVG 源文本。
        strip_png_fallback: 删除 <switch> 里的 PNG 位图回退（体积大头）。默认开启，
            面向浏览器/网页场景；需要在 Inkscape/SVG→PDF/邮件客户端里也显示文字时置 False。
        keep_content: 保留根 <svg> 的 content 内嵌源，方便日后用 drawio 再编辑。默认删除。
    """
    # 去顶部样板
    svg = _RE_XML_DECL.sub("", svg)
    svg = _RE_COMMENT.sub("", svg)
    svg = _RE_DOCTYPE.sub("", svg)

    # 删根 <svg> 的 content（内嵌 mxGraph 源）
    if not keep_content:
        svg = _RE_CONTENT.sub("", svg, count=1)

    # 剥掉 <switch> 里的 PNG 位图回退：仅当该 switch 同时含 foreignObject 时才删 image，
    # 这样不在 switch 里的真实内容图片不受影响。
    if strip_png_fallback:
        def _strip(m: re.Match) -> str:
            block = m.group(0)
            if "<foreignObject" not in block:
                return block
            return _RE_IMAGE.sub("", block)

        svg = _RE_SWITCH.sub(_strip, svg)

    return svg.strip() + "\n"
