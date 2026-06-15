"""
抽象渲染器基类。

所有输出后端（DOCX / PDF / HTML / ...）继承此类，
实现 _render_* 方法即可。
"""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Union

from .nodes import DocumentNode


class Renderer(ABC):
    """渲染器抽象基类"""

    # 输出格式名，子类必须覆盖
    format_name: str = "unknown"
    # 输出文件扩展名
    file_extension: str = ""

    @abstractmethod
    def render(self, document: DocumentNode, output_path: Union[str, Path]) -> None:
        """
        将 DocumentNode 树渲染到输出文件。

        Args:
            document: 解析后的文档节点树
            output_path: 输出文件路径
        """
        ...

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} → .{self.file_extension}>"
