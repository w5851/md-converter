"""
md-converter Web 界面 —— 基于 Streamlit。

本地运行:
    streamlit run web/streamlit_app.py

部署到 Streamlit Cloud:
    推送到 GitHub，在 streamlit.io/cloud 关联仓库即可。
"""

import streamlit as st
import tempfile
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from md_converter import parse, DocxRenderer, __version__

st.set_page_config(
    page_title="md-converter",
    page_icon="📄",
    layout="centered",
)

st.title("📄 md-converter")
st.caption(f"Markdown → Word / PDF 转换工具  v{__version__}")

# ── 侧边栏 ──
with st.sidebar:
    st.header("⚙️ 设置")
    output_format = st.selectbox(
        "输出格式",
        options=["docx"],
        format_func=lambda x: {"docx": "Word (.docx)"}.get(x, x),
    )

    st.divider()
    st.markdown("**关于**")
    st.markdown(f"版本: {__version__}")
    st.markdown("[GitHub](https://github.com/w5851/md-converter)")

# ── 主区域 ──
tab1, tab2 = st.tabs(["📝 粘贴内容", "📁 上传文件"])

with tab1:
    st.markdown("### 粘贴 Markdown 内容")
    text_input = st.text_area(
        "在此粘贴 Markdown 文本",
        height=300,
        placeholder="# 标题\n\n这是 **Markdown** 内容...",
        label_visibility="collapsed",
    )

    col1, col2 = st.columns([1, 3])
    with col1:
        convert_btn = st.button("🔄 转换并下载", type="primary", use_container_width=True)

    if convert_btn and text_input.strip():
        with st.spinner("转换中..."):
            try:
                doc = parse(text_input)
                renderer = DocxRenderer()
                with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
                    renderer.render(doc, tmp.name)
                    tmp_path = tmp.name

                with open(tmp_path, "rb") as f:
                    st.download_button(
                        label="📥 下载 .docx",
                        data=f,
                        file_name="output.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True,
                    )
                os.unlink(tmp_path)
                st.success("转换完成！点击上方按钮下载")
            except Exception as e:
                st.error(f"转换失败: {e}")
    elif convert_btn:
        st.warning("请先输入 Markdown 内容")

with tab2:
    st.markdown("### 上传 Markdown 文件")
    uploaded_file = st.file_uploader(
        "选择 .md 文件",
        type=["md", "markdown", "txt"],
        label_visibility="collapsed",
    )

    if uploaded_file:
        st.info(f"已选择: {uploaded_file.name}")

        col1, col2 = st.columns([1, 3])
        with col1:
            upload_convert = st.button("🔄 转换文件", type="primary", use_container_width=True)

        if upload_convert:
            with st.spinner("转换中..."):
                try:
                    content = uploaded_file.read().decode("utf-8")
                    doc = parse(content)
                    renderer = DocxRenderer()
                    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
                        renderer.render(doc, tmp.name)
                        tmp_path = tmp.name

                    # 生成输出文件名
                    orig_name = Path(uploaded_file.name).stem
                    output_name = f"{orig_name}.docx"

                    with open(tmp_path, "rb") as f:
                        st.download_button(
                            label=f"📥 下载 {output_name}",
                            data=f,
                            file_name=output_name,
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            use_container_width=True,
                        )
                    os.unlink(tmp_path)
                    st.success(f"转换完成！")
                except Exception as e:
                    st.error(f"转换失败: {e}")

# ── 底部 ──
st.divider()
st.caption(
    "支持 Markdown 语法：标题 (#)、加粗 (**)、斜体 (*)、代码块 (```)、"
    "有序/无序列表、分割线 (---)"
)
