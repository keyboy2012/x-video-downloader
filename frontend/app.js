const urlInput = document.getElementById("url");
const parseButton = document.getElementById("parse");
const downloadButton = document.getElementById("download");
const statusBox = document.getElementById("status");
const preview = document.getElementById("preview");
let parsedUrl = "";

function status(message) {
  statusBox.textContent = message;
}

function validUrl(value) {
  try {
    const u = new URL(value);
    return ["x.com", "www.x.com", "twitter.com", "www.twitter.com", "mobile.twitter.com"].includes(u.hostname)
      && /\/status\/\d+/.test(u.pathname);
  } catch {
    return false;
  }
}

parseButton.addEventListener("click", async () => {
  const value = urlInput.value.trim();
  preview.hidden = true;
  parsedUrl = "";
  if (!validUrl(value)) {
    status("请粘贴有效的 X 视频帖子链接。");
    return;
  }
  parseButton.disabled = true;
  status("正在解析，请稍候…");
  try {
    const response = await fetch("/api/info", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({url: value})
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "解析失败");
    parsedUrl = value;
    document.getElementById("title").textContent = data.title || "X 视频";
    document.getElementById("meta").textContent =
      [data.uploader, data.duration ? `${data.duration} 秒` : ""].filter(Boolean).join(" · ");
    const img = document.getElementById("thumb");
    if (data.thumbnail) {
      img.src = data.thumbnail;
      img.hidden = false;
    } else {
      img.hidden = true;
    }
    preview.hidden = false;
    status("解析成功，可以下载。");
  } catch (error) {
    status(error.message);
  } finally {
    parseButton.disabled = false;
  }
});

downloadButton.addEventListener("click", async () => {
  if (!parsedUrl) return;
  downloadButton.disabled = true;
  status("正在下载并合并视频与声音，请保持页面打开…");
  try {
    const response = await fetch("/api/download", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({url: parsedUrl})
    });
    if (!response.ok) {
      const data = await response.json();
      throw new Error(data.detail || "下载失败");
    }
    const blob = await response.blob();
    const objectUrl = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = objectUrl;
    a.download = "x-video.mp4";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(objectUrl), 60000);
    status("下载已开始，请在浏览器下载记录中查看。");
  } catch (error) {
    status(error.message);
  } finally {
    downloadButton.disabled = false;
  }
});
