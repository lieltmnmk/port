from pathlib import Path

from flask import Flask, abort, render_template, request, send_from_directory
from werkzeug.security import safe_join

BASE = Path(__file__).parent
MEDIA = BASE / "media"
ALLOWED = {".mp4"}

app = Flask(__name__)
MEDIA.mkdir(exist_ok=True)


def list_videos(query=""):
    """Return all .mp4 files in media/, optionally filtered by title."""
    q = query.strip().lower()
    videos = []
    for p in sorted(MEDIA.iterdir()):
        if p.is_file() and p.suffix.lower() in ALLOWED and q in p.stem.lower():
            videos.append({
                "file": p.name,
                "title": p.stem.replace("_", " ").replace("-", " "),
                "size": round(p.stat().st_size / 1_048_576, 1),  # MB
            })
    return videos


def valid_video(name):
    path = safe_join(str(MEDIA), name)
    return bool(path) and Path(path).is_file() and Path(path).suffix.lower() in ALLOWED


@app.route("/")
def index():
    q = request.args.get("q", "")
    return render_template("index.html", videos=list_videos(q), q=q)


@app.route("/watch/<path:filename>")
def watch(filename):
    if not valid_video(filename):
        abort(404)
    title = Path(filename).stem.replace("_", " ").replace("-", " ")
    others = [v for v in list_videos() if v["file"] != filename]
    return render_template("watch.html", file=filename, title=title, others=others)


@app.route("/stream/<path:filename>")
def stream(filename):
    """Serve the video with HTTP Range support (seeking works)."""
    if not valid_video(filename):
        abort(404)
    return send_from_directory(MEDIA, filename, mimetype="video/mp4", conditional=True)


if __name__ == "__main__":
    # 0.0.0.0 makes it reachable from other devices on your LAN
    app.run(host="0.0.0.0", port=5000, debug=True)
