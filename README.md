# X 视频下载器

手机网页界面 + FastAPI/yt-dlp 轻量解析服务。粘贴 X 帖子链接，先解析视频信息，再请求服务端下载 MP4。

## 项目结构

- `backend/main.py`：FastAPI API、链接校验、视频解析和下载
- `backend/requirements.txt`：Python 依赖
- `backend/Dockerfile`：包含 ffmpeg 的容器镜像
- `frontend/`：手机网页界面
- `render.yaml`：Render Blueprint 部署配置

## 部署到 Render

1. 登录 Render，选择 **New → Blueprint**。
2. 连接 GitHub 并选择 `keyboy2012/x-video-downloader`。
3. Render 读取仓库根目录的 `render.yaml`，按提示创建 Web Service。
4. 部署完成后打开 Render 提供的 HTTPS 地址。

## 本地运行

在仓库根目录安装依赖，并确保系统已安装 ffmpeg：

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.main:app --reload
```

浏览器打开 http://127.0.0.1:8000 。

## 重要说明

- 仅用于下载你拥有权利或获准保存的公开视频。
- 不绕过私密账号、登录墙、付费内容、地区限制或其他访问控制。
- X 的访问策略和页面结构可能变化；部分视频可能无法解析。
- 免费托管服务可能有请求时长、内存和带宽限制。
- 上线前建议增加访问频率限制、日志策略和服务端资源上限。
