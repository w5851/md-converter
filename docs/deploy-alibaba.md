# md-converter 阿里云部署笔记

本文档面向当前学习进度：已经能 SSH 登录服务器，已经安装 Docker，并跑通过 Nginx 测试容器和 FastAPI Hello World。

## 当前部署模型

- 本地开发：在 `D:\Desktop\md-converter` 修改和验证代码。
- 服务器运行：用 Docker 构建镜像并运行 Streamlit 容器。
- 访问方式：当前 Compose 直接把服务器 `80` 端口映射到容器内 `8501`，浏览器访问 `http://服务器IP`。

## 关键概念

- `Dockerfile`：定义如何把项目打包成镜像。
- `python:3.11-slim`：Docker 镜像里的 Python 运行环境，和本机 Python 可以不同；项目声明支持 Python 3.10+。
- `PIP_INDEX_URL`：镜像构建时默认使用阿里云 PyPI 镜像，降低服务器下载依赖超时的概率。
- `compose.yaml`：定义如何启动容器、映射端口、设置重启策略。
- `8501`：Streamlit 默认服务端口。当前只在容器内使用，对外通过宿主机 `80` 暴露。
- 反向代理：Nginx 接收 `80/443` 请求，再转发给本机 `8501` 的 Streamlit。

## 本地移动目录后的修复

如果项目路径移动过，之前的 editable 安装可能仍指向旧目录，表现为：

```bash
md-convert --version
# ModuleNotFoundError: No module named 'md_converter'
```

在新项目根目录重新安装即可：

```bash
cd D:\Desktop\md-converter
python -m pip install -e .
md-convert --version
```

可用下面命令确认 import 指向新路径：

```bash
python -c "import os, tempfile; os.chdir(tempfile.gettempdir()); import md_converter; print(md_converter.__file__)"
```

期望输出类似：

```text
D:\Desktop\md-converter\md_converter\__init__.py
```

## 本地验证

安装 Web 依赖：

```bash
python -m pip install -r requirements.txt
```

启动 Web：

```bash
streamlit run web/streamlit_app.py
```

命令行烟雾测试：

```bash
md-convert sample.md -o sample.docx
```

## 服务器直接 Docker 部署

登录服务器：

```bash
ssh root@123.56.157.152
```

进入项目目录后启动：

```bash
cd /opt/md-converter
docker compose up -d --build
```

如果服务器没有 `docker compose` 子命令，也可以使用原生命令：

```bash
cd /opt/md-converter
docker build -t md-converter:latest .
docker rm -f md-converter 2>/dev/null || true
docker run -d --name md-converter --restart unless-stopped -p 8501:8501 md-converter:latest
```

检查运行状态：

```bash
docker ps
docker logs --tail=80 md-converter
curl http://127.0.0.1:8501/_stcore/health
```

公网访问前，需要在阿里云安全组放行 TCP `80`。浏览器访问：

```text
http://123.56.157.152
```

如果你想保留 `8501` 端口形式，把 `compose.yaml` 中的端口映射改成：

```yaml
ports:
  - "8501:8501"
```

然后在阿里云安全组放行 TCP `8501`。

## 可选：宿主机 Nginx 反向代理

当前 Compose 已经直接占用宿主机 `80`。如果以后希望改成 Nginx 反向代理，需要先把 `compose.yaml` 改回 `8501:8501`，让 Nginx 占用 `80`：

```bash
dnf install -y nginx
cp /opt/md-converter/deploy/nginx-md-converter.conf /etc/nginx/conf.d/md-converter.conf
nginx -t
systemctl enable --now nginx
systemctl reload nginx
```

此时阿里云安全组需要放行 TCP `80`。Nginx 的作用是把外部 `80` 端口请求转发给本机 `8501` 的 Streamlit 容器。

## 更新部署

如果代码来自 GitHub：

```bash
cd /opt/md-converter
git pull
docker compose up -d --build
```

如果代码是从本地上传到服务器，重新上传后执行：

```bash
cd /opt/md-converter
docker compose up -d --build
```

## 常用排查命令

```bash
docker ps -a
docker logs --tail=120 md-converter
docker inspect md-converter --format '{{json .State.Health}}'
ss -tulpn
curl -I http://127.0.0.1:8501
```
