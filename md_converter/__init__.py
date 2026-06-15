"""
md-converter: Markdown 转换为多种格式的通用工具。

用法:
    from md_converter import parse, DocxRenderer

    doc = parse(markdown_text)
    renderer = DocxRenderer()
    renderer.render(doc, "output.docx")

CLI:
    md-convert input.md -o output.docx
    md-convert *.md                      # 批量转换
"""

__version__ = "1.0.0"
__author__ = "w5851"

from .parser import parse
from .docx_renderer import DocxRenderer
from .renderer import Renderer

# 后续扩展：
# from .pdf_renderer import PdfRenderer
# from .html_renderer import HtmlRenderer

__all__ = [
    "parse",
    "DocxRenderer",
    "Renderer",
    "__version__",
]
