import glob
import os
import re
import shutil
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl
from starlette.background import BackgroundTask

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
app = FastAPI(title="X Video Downloader", version="1.0.0")


class VideoRequest(BaseModel):
    url: HttpUrl


def validate_x_url(value: str) -> str:
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    allowed = {
        "x.com", "www.x.com", "twitter.com",
        "www.twitter.com", "mobile.twitter.com",
    }
    if host not in allowed or not re.search(r"/status/\d+", parsed.path):
        raise HTTPException(
            status_code=400,
            detail="请输入有效的 x.com 或 twitter.com 帖子链接。",
        )
    return value


def ydl_options(**extra):
    return {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "socket_timeout": 25,
        "retries": 2,
        **extra,
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/info")
def video_info(body: VideoRequest):
    url = validate_x_url(str(body.url))
    try:
        with yt_dlp.YoutubeDL(ydl_options(skip_download=True)) as ydl:
            info = ydl.extract_info(url, download=False)
        return {
            "title": info.get("title") or "X 视频",
            "uploader": info.get("uploader") or info.get("channel") or "",
            "duration": info.get("duration"),
            "thumbnail": info.get("thumbnail"),
        }
    except Exception as exc:
        raise HTTPException(
            status_code=422,
            detail=f"解析失败：{str(exc)[:300]}。请确认视频公开可访问且链接有效。",
        )


@app.post("/api/download")
def download_video(body: VideoRequest):
    url = validate_x_url(str(body.url))
    temp_dir = tempfile.mkdtemp(prefix="x-video-")
    try:
        options = ydl_options(
            format="bv*+ba/b",
            merge_output_format="mp4",
            outtmpl=os.path.join(temp_dir, "%(id)s.%(ext)s"),
        )
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])

        candidates = glob.glob(os.path.join(temp_dir, "*.mp4"))
        if not candidates:
            candidates = [
                p for p in glob.glob(os.path.join(temp_dir, "*"))
                if os.path.isfile(p)
            ]
        if not candidates:
            raise RuntimeError("下载完成但没有找到输出文件。")

        output = max(candidates, key=os.path.getsize)
        return FileResponse(
            output,
            media_type="video/mp4",
            filename=Path(output).name,
            background=BackgroundTask(
                lambda: shutil.rmtree(temp_dir, ignore_errors=True)
            ),
        )
    except Exception as exc:
        shutil.rmtree(temp_dir, ignore_errors=True)
        raise HTTPException(
            status_code=422,
            detail=f"下载失败：{str(exc)[:300]}。部分视频可能需要登录或受访问限制。",
        )


if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
