"""
Markdown 解析器 —— 将 Markdown 文本转换为中间节点树。

所有 Renderer 共享同一份解析逻辑。
添加新输出格式时无需修改此文件。
"""

import re
from typing import List

from .nodes import (
    DocumentNode, HeadingNode, ParagraphNode,
    CodeBlockNode, ListNode, HorizontalRuleNode,
    parse_inline
)


def parse(markdown_text: str) -> DocumentNode:
    """
    解析 Markdown 文本，返回 DocumentNode 树。

    Args:
        markdown_text: 完整的 Markdown 原始文本

    Returns:
        DocumentNode: 包含所有块级节点的文档树
    """
    # 如果整个文件被 ```markdown 或 ``` 包裹，去掉外层
    text = markdown_text
    stripped = text.strip()
    if stripped.startswith("```"):
        first_nl = text.index("\n")
        text = text[first_nl + 1:]
        if text.rstrip().endswith("```"):
            text = text[:text.rstrip().rindex("```")].rstrip()

    lines = text.split("\n")
    doc = DocumentNode()
    i = 0
    in_code_block = False
    code_buffer: List[str] = []

    while i < len(lines):
        line = lines[i]

        # ── 代码块边界 ──
        if line.strip().startswith("```"):
            if in_code_block:
                doc.children.append(CodeBlockNode(lines=code_buffer))
                code_buffer = []
                in_code_block = False
            else:
                in_code_block = True
                code_buffer = []
            i += 1
            continue

        if in_code_block:
            code_buffer.append(line)
            i += 1
            continue

        # ── 空行：跳过 ──
        if line.strip() == "":
            i += 1
            continue

        # ── 分割线 ──
        if line.strip() in ("---", "***", "___", "* * *"):
            doc.children.append(HorizontalRuleNode())
            i += 1
            continue

        # ── 标题 ──
        heading_match = re.match(r"^(#{1,4})\s+(.*)", line)
        if heading_match:
            level = len(heading_match.group(1))
            content = parse_inline(heading_match.group(2))
            doc.children.append(HeadingNode(level=level, content=content))
            i += 1
            continue

        # ── 无序列表 ──
        ul_match = re.match(r"^(\s*)[-*+]\s+(.*)", line)
        if ul_match:
            items = []
            while i < len(lines):
                current_match = re.match(r"^(\s*)[-*+]\s+(.*)", lines[i])
                if not current_match:
                    break
                items.append(parse_inline(current_match.group(2)))
                i += 1
            if items:
                doc.children.append(ListNode(items=items, ordered=False))
            continue

        # ── 有序列表 ──
        ol_match = re.match(r"^(\s*)(\d+)\.\s+(.*)", line)
        if ol_match:
            items = []
            start = int(ol_match.group(2))
            while i < len(lines):
                current_match = re.match(r"^(\s*)(\d+)\.\s+(.*)", lines[i])
                if not current_match:
                    break
                items.append(parse_inline(current_match.group(3)))
                i += 1
            if items:
                doc.children.append(ListNode(
                    items=items, ordered=True, start=start
                ))
            continue

        # ── 普通段落 ──
        doc.children.append(ParagraphNode(content=parse_inline(line.strip())))
        i += 1

    # 残留代码块（文件末尾未闭合）
    if code_buffer:
        doc.children.append(CodeBlockNode(lines=code_buffer))

    return doc
