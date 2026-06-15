"""
DOCX 渲染器 —— 将中间节点树渲染为 Word 文档。

使用 python-docx 库，精确映射每个节点到对应的 Word 元素。
"""

from pathlib import Path
from typing import Union

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from .nodes import (
    DocumentNode, HeadingNode, ParagraphNode,
    CodeBlockNode, ListNode, HorizontalRuleNode, InlineText
)
from .renderer import Renderer


class DocxRenderer(Renderer):
    """Markdown → Word (.docx) 渲染器"""

    format_name = "docx"
    file_extension = "docx"

    def __init__(
        self,
        body_font: str = "微软雅黑",
        body_size: int = 11,
        code_font: str = "Consolas",
        code_size: float = 9.5,
        code_bg: str = "F5F5F5",
    ):
        self.body_font = body_font
        self.body_size = body_size
        self.code_font = code_font
        self.code_size = code_size
        self.code_bg = code_bg
        self._doc: Document = None

    # ── 公共入口 ──

    def render(self, document: DocumentNode, output_path: Union[str, Path]) -> None:
        self._doc = Document()
        self._setup_styles()

        for node in document.children:
            self._dispatch(node)

        self._doc.save(str(output_path))

    # ── 节点分发 ──

    def _dispatch(self, node):
        if isinstance(node, HeadingNode):
            self._render_heading(node)
        elif isinstance(node, ParagraphNode):
            self._render_paragraph(node)
        elif isinstance(node, CodeBlockNode):
            self._render_code_block(node)
        elif isinstance(node, ListNode):
            self._render_list(node)
        elif isinstance(node, HorizontalRuleNode):
            self._render_horizontal_rule(node)
        else:
            # 未知节点：跳过
            pass

    # ── 各节点渲染 ──

    def _render_heading(self, node: HeadingNode):
        text = self._inlines_to_text(node.content)
        h = self._doc.add_heading(text, level=node.level)
        for run in h.runs:
            run.font.name = self.body_font
            run._element.rPr.rFonts.set(qn("w:eastAsia"), self.body_font)

    def _render_paragraph(self, node: ParagraphNode):
        if not node.content or (
            len(node.content) == 1 and not node.content[0].text.strip()
        ):
            # 空段落
            self._doc.add_paragraph()
            return

        p = self._doc.add_paragraph()
        for inline in node.content:
            run = p.add_run(inline.text)
            if inline.bold:
                run.bold = True
            if inline.italic:
                run.italic = True

    def _render_code_block(self, node: CodeBlockNode):
        for line in node.lines:
            p = self._doc.add_paragraph()
            self._set_shading(p, self.code_bg)
            run = p.add_run(line)
            run.font.name = self.code_font
            run.font.size = Pt(self.code_size)
            run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = Pt(14)

    def _render_list(self, node: ListNode):
        for idx, item in enumerate(node.items):
            p = self._doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)

            if node.ordered:
                prefix = f"{node.start + idx}. "
            else:
                prefix = "• "
            p.add_run(prefix)

            for inline in item:
                run = p.add_run(inline.text)
                if inline.bold:
                    run.bold = True
                if inline.italic:
                    run.italic = True

    def _render_horizontal_rule(self, node: HorizontalRuleNode):
        p = self._doc.add_paragraph()
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(6)
        pPr = p._element.get_or_add_pPr()
        pBdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "4")
        bottom.set(qn("w:color"), "999999")
        pBdr.append(bottom)
        pPr.append(pBdr)

    # ── 辅助方法 ──

    def _setup_styles(self):
        style = self._doc.styles["Normal"]
        font = style.font
        font.name = self.body_font
        font.size = Pt(self.body_size)
        style.element.rPr.rFonts.set(qn("w:eastAsia"), self.body_font)

        for section in self._doc.sections:
            section.top_margin = Cm(2.0)
            section.bottom_margin = Cm(2.0)
            section.left_margin = Cm(2.5)
            section.right_margin = Cm(2.5)

    def _set_shading(self, paragraph, color: str):
        pPr = paragraph._element.get_or_add_pPr()
        shading = OxmlElement("w:shd")
        shading.set(qn("w:fill"), color)
        shading.set(qn("w:val"), "clear")
        pPr.append(shading)

    @staticmethod
    def _inlines_to_text(inlines: list) -> str:
        return "".join(i.text for i in inlines)
