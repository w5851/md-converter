"""
Markdown 中间表示节点定义。

Parser 将 Markdown 文本解析为这些节点的树，
各 Renderer 消费这棵树生成目标格式。
"""

from dataclasses import dataclass, field
from typing import List, Optional


# ── 行内元素 ──

@dataclass
class InlineText:
    """一段行内文本（可带格式）"""
    text: str
    bold: bool = False
    italic: bool = False


# ── 块级节点 ──

@dataclass
class HeadingNode:
    """标题 H1-H4"""
    level: int
    content: List[InlineText]

    def __post_init__(self):
        if self.level < 1 or self.level > 4:
            raise ValueError(f"Heading level must be 1-4, got {self.level}")


@dataclass
class ParagraphNode:
    """普通段落"""
    content: List[InlineText]


@dataclass
class CodeBlockNode:
    """代码块"""
    lines: List[str]
    language: str = ""


@dataclass
class ListNode:
    """列表（有序或无序）"""
    items: List[List[InlineText]]  # 每个 item 是一段 InlineText 列表
    ordered: bool = False
    start: int = 1  # 有序列表起始编号


@dataclass
class HorizontalRuleNode:
    """分割线"""
    pass


@dataclass
class DocumentNode:
    """文档根节点"""
    children: List = field(default_factory=list)


# ── 辅助函数 ──

def inline_text(text: str, bold: bool = False, italic: bool = False) -> InlineText:
    """快捷创建 InlineText"""
    return InlineText(text=text, bold=bold, italic=italic)


def parse_inline(text: str) -> List[InlineText]:
    """
    解析行内 Markdown 格式，返回 InlineText 列表。

    支持：
        **加粗**
        *斜体*
        普通文本
    """
    import re

    if not text:
        return [InlineText(text="")]

    result = []
    # 匹配 **bold** 或 *italic*
    pattern = r"(\*\*.*?\*\*|\*[^*].*?\*)"
    parts = re.split(pattern, text)

    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            result.append(InlineText(text=part[2:-2], bold=True))
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            result.append(InlineText(text=part[1:-1], italic=True))
        else:
            result.append(InlineText(text=part))

    return result if result else [InlineText(text="")]
