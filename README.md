# md-converter

Markdown 格式转换工具 —— 将 `.md` 转换为 `.docx`（Word）、`.pdf` 等格式。

## 特性

- 🎯 **精确转换**：结构化解析，不会残留 `###`、`**` 等 Markdown 语法标记
- 🧩 **可扩展**：Parser → 中间节点树 → Renderer 架构，加新格式只需写渲染器
- 🖥️ **CLI + Web**：命令行全局使用 + Streamlit 网页界面
- 🇨🇳 **中文友好**：默认微软雅黑正文，等宽代码用 Consolas

## 安装

```bash
# 从 GitHub 安装（推荐）
pip install git+https://github.com/w5851/md-converter.git

# 或本地开发安装
git clone https://github.com/w5851/md-converter.git
cd md-converter
pip install -e .
```

安装后，在任何目录都可以使用 `md-convert` 命令。

## 命令行用法

```bash
# 单个文件（自动生成同名 .docx）
md-convert article.md

# 指定输出路径
md-convert article.md -o output.docx

# 批量转换
md-convert *.md

# 交互模式（无参数）
md-convert
```

## Web 界面

```bash
# 本地启动
streamlit run web/streamlit_app.py

# 或部署到 Streamlit Cloud（免费）
# 推送代码后在 https://streamlit.io/cloud 关联仓库
```

## Docker 部署

```bash
docker compose up -d --build
```

启动后访问 `http://服务器IP`。阿里云部署步骤见 `docs/deploy-alibaba.md`。

## 项目架构

```
md-converter/
├── md_converter/          # 核心包
│   ├── nodes.py           #   中间节点定义
│   ├── parser.py          #   Markdown → 节点树
│   ├── renderer.py        #   抽象渲染器基类
│   ├── docx_renderer.py   #   → .docx 输出
│   └── cli.py             #   命令行入口
├── web/
│   └── streamlit_app.py   # Streamlit Web UI
└── tests/
```

```
用户输入 .md
    ↓
parser.py   ─→  [HeadingNode, ParagraphNode, CodeBlockNode, ...]
    ↓                    ↓                    ↓
docx_renderer     pdf_renderer        html_renderer
```

## 扩展新格式

1. 在 `md_converter/` 下新建 `xxx_renderer.py`
2. 继承 `Renderer` 基类，实现 `render()` 方法
3. 在 `cli.py` 的 `RENDERERS` 字典中注册

```python
# 示例：添加 PDF 渲染器
from md_converter.renderer import Renderer

class PdfRenderer(Renderer):
    format_name = "pdf"
    file_extension = "pdf"

    def render(self, document, output_path):
        # 实现 PDF 输出逻辑
        pass
```

## License

MIT
