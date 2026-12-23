from flask import Flask, request, jsonify, render_template_string
import subprocess, os, json

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Live Player</title>
<script src="https://cdn.jsdelivr.net/npm/hls.js@latest"></script>
<style>
body { background: #000; color: #fff; text-align: center; font-family: sans-serif; margin: 0; padding: 20px; }
input { width: 90%; max-width: 500px; padding: 12px; border-radius: 10px; border: none; outline: none; }
button, select { padding: 12px 15px; border-radius: 10px; border: none; background: #ff0055; color: #fff; font-weight: bold; margin-top: 10px; cursor: pointer; }
select { background: #222; min-width: 150px; }
video { width: 100%; max-width: 800px; margin-top: 20px; background: #000; border-radius: 12px; display: none; }
#status { margin-top: 10px; color: #aaa; }
#qualityBox { display: none; margin-top: 10px; }
</style>
</head>
<body>
<h2>💖 Live Player 💖</h2>
<input id="link" type="text" placeholder="Paste Live Link Here...">
<br>
<button onclick="getQualities()">🔍 Get Quality</button>
<div id="qualityBox">
<select id="quality"></select>
<button onclick="playLive()">▶️ Play Live</button>
</div>
<p id="status"></p>
<video id="video" controls autoplay playsinline></video>
<script>
let hls = null;
let masterM3U8 = "";
async function getQualities() {
  const link = document.getElementById('link').value;
  const status = document.getElementById('status');
  if (!link) { status.innerText = "Please Paste Link Baby!"; return; }
  status.innerText = "Getting Qualities... 💖";
  const res = await fetch('/get_qualities', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({link: link})
  });
  const data = await res.json();
  if (data.qualities) {
    masterM3U8 = data.master;
    const q = document.getElementById('quality');
    q.innerHTML = "";
    data.qualities.forEach(item => {
      const opt = document.createElement('option');
      opt.value = item.url;
      opt.text = item.label;
      q.appendChild(opt);
    });
    document.getElementById('qualityBox').style.display = "block";
    status.innerText = "Pick Quality Baby! 🥰";
  } else {
    status.innerText = "Not Found Baby! 🥺";
  }
}
function playLive() {
  const url = document.getElementById('quality').value;
  const video = document.getElementById('video');
  const status = document.getElementById('status');
  video.style.display = "block";
  if (hls) { hls.destroy(); hls = null; }
  status.innerText = "Playing... 🥰";
  if (Hls.isSupported()) {
    hls = new Hls();
    hls.loadSource(url);
    hls.attachMedia(video);
    hls.on(Hls.Events.MANIFEST_PARSED, function() { video.play(); });
  } else if (video.canPlayType('application/vnd.apple.mpegurl')) {
    video.src = url;
    video.play();
  } else {
    video.src = url;
  }
}
</script>
</body>
</html>
"""

def get_qualities(link):
    try:
        r = subprocess.run(["yt-dlp", "-j", "--no-playlist", link], capture_output=True, text=True, timeout=30)
        data = json.loads(r.stdout)
        master = data.get("manifest_url") or ""
        quals = []
        seen = set()
        for f in data.get("formats", []):
            h = f.get("height")
            url = f.get("url", "")
            if h and h not in seen and "m3u8" in url:
                quals.append({"label": f"{h}p", "url": url, "height": h})
                seen.add(h)
        quals.sort(key=lambda x: x["height"])
        if master:
            quals.insert(0, {"label": "Auto ✨", "url": master, "height": 0})
        return quals, master
    except Exception as e:
        print(e)
        return None, None

@app.route("/")
def index():
    return render_template_string(HTML)

@app.route("/get_qualities", methods=["POST"])
def get_qualities_route():
    link = request.json.get("link", "").strip()
    quals, master = get_qualities(link)
    if quals:
        return jsonify({"qualities": quals, "master": master})
    return jsonify({"error": "Not Found"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
