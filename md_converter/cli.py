"""
md-convert: 统一命令行入口。

用法:
    md-convert input.md -o output.docx        # 单个文件
    md-convert input.md                        # 自动生成同名 .docx
    md-convert *.md                            # 批量转换
    md-convert                                  # 交互模式
"""

import sys
import os
import glob
import argparse
from pathlib import Path

from md_converter import parse, DocxRenderer, __version__


# ── 渲染器注册表（添加新格式时在这里注册） ──
RENDERERS = {
    "docx": DocxRenderer,
    # "pdf": PdfRenderer,      # 后续扩展
    # "html": HtmlRenderer,    # 后续扩展
}

# 格式 → 扩展名映射
FORMAT_EXTENSIONS = {
    "docx": ".docx",
    "pdf": ".pdf",
    "html": ".html",
}


def detect_format(output_path: str) -> str:
    """根据输出文件扩展名检测目标格式"""
    ext = Path(output_path).suffix.lower()
    for fmt, fmt_ext in FORMAT_EXTENSIONS.items():
        if ext == fmt_ext:
            return fmt
    return "docx"  # 默认


def convert_file(md_path: str, output_path: str = None, fmt: str = None):
    """转换单个 Markdown 文件"""
    if not os.path.exists(md_path):
        print(f"  错误：文件不存在 - {md_path}")
        return False

    # 确定输出路径和格式
    if output_path:
        out = output_path
        fmt = fmt or detect_format(output_path)
    else:
        fmt = fmt or "docx"
        out = str(Path(md_path).with_suffix(FORMAT_EXTENSIONS.get(fmt, ".docx")))

    if fmt not in RENDERERS:
        print(f"  错误：不支持的格式 '{fmt}'，可用格式: {list(RENDERERS.keys())}")
        return False

    try:
        with open(md_path, "r", encoding="utf-8") as f:
            content = f.read()

        doc = parse(content)
        renderer = RENDERERS[fmt]()
        renderer.render(doc, out)

        size_kb = os.path.getsize(out) / 1024
        print(f"  [OK] {Path(md_path).name} -> {Path(out).name} ({size_kb:.1f} KB)")
        return True
    except Exception as e:
        print(f"  失败: {md_path} - {e}")
        return False


def interactive_mode():
    """交互模式：列出 .md 文件让用户选择"""
    md_files = glob.glob("*.md")
    if not md_files:
        print("当前目录没有 .md 文件。")
        return

    print(f"\n📄 当前目录找到 {len(md_files)} 个 .md 文件：\n")
    for idx, f in enumerate(md_files, 1):
        print(f"  {idx:2d}. {f}")

    print("\n输入序号转换（多个用空格分隔，all=全部，q=退出）")
    print("格式: [序号] [格式]  例如: 1 docx  或  all")
    try:
        choice = input("> ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return

    if choice.lower() == "q":
        return

    parts = choice.split()

    # 解析格式参数
    fmt = "docx"
    indices_str = parts
    if parts and parts[-1] in RENDERERS:
        fmt = parts[-1]
        indices_str = parts[:-1]

    if not indices_str:
        return

    if indices_str[0].lower() == "all":
        targets = md_files
    else:
        targets = []
        for c in indices_str:
            try:
                targets.append(md_files[int(c) - 1])
            except (ValueError, IndexError):
                print(f"  跳过无效序号: {c}")

    print(f"\n转换 {len(targets)} 个文件 (格式: {fmt})...\n")
    ok = 0
    for p in targets:
        if convert_file(p, fmt=fmt):
            ok += 1
    print(f"\n完成: {ok}/{len(targets)} 成功")


def main():
    # 强制 UTF-8 输出（Windows GBK 终端兼容）
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    parser = argparse.ArgumentParser(
        prog="md-convert",
        description="Markdown 格式转换工具 —— 将 .md 转为 .docx / .pdf 等",
        epilog="示例: md-convert article.md | md-convert *.md | md-convert input.md -o output.docx",
    )
    parser.add_argument(
        "files", nargs="*",
        help="要转换的 Markdown 文件（支持通配符 *.md）"
    )
    parser.add_argument(
        "-o", "--output", metavar="PATH",
        help="输出文件路径（仅限单个输入文件）"
    )
    parser.add_argument(
        "-f", "--format", choices=list(RENDERERS.keys()),
        default="docx",
        help=f"输出格式（默认: docx，可用: {', '.join(RENDERERS.keys())}）"
    )
    parser.add_argument(
        "-v", "--version", action="version",
        version=f"md-converter {__version__}"
    )

    args = parser.parse_args()

    # 交互模式（无参数）
    if not args.files:
        interactive_mode()
        return

    # 展开通配符
    targets = []
    for pattern in args.files:
        matched = glob.glob(pattern)
        if matched:
            targets.extend(matched)
        else:
            print(f"  未找到匹配: {pattern}")

    if not targets:
        print("没有找到任何 .md 文件。")
        return

    # -o 只能用于单个文件
    if args.output and len(targets) > 1:
        print("错误: -o 参数只能用于单个文件转换")
        sys.exit(1)

    # 执行转换
    print(f"\n转换 {len(targets)} 个文件 (格式: {args.format})...\n")
    ok = 0
    for p in targets:
        output = args.output if args.output and len(targets) == 1 else None
        if convert_file(p, output, args.format):
            ok += 1

    print(f"\n完成: {ok}/{len(targets)} 成功")
    if ok < len(targets):
        sys.exit(1)


if __name__ == "__main__":
    main()
