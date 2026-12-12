from flask import Flask, request, jsonify
from youtube_transcript_api import YouTubeTranscriptApi
from urllib.parse import urlparse, parse_qs

app = Flask(__name__)

def get_video_id(url):
    parsed = urlparse(url)
    if parsed.hostname in ("youtu.be", "www.youtu.be"):
        return parsed.path.lstrip("/")
    if parsed.hostname in ("youtube.com", "www.youtube.com", "m.youtube.com"):
        if parsed.path == "/watch":
            return parse_qs(parsed.query).get("v", [None])[0]
        if parsed.path.startswith("/shorts/"):
            return parsed.path.split("/")[2]
    return None

@app.get("/")
def health():
    return {"status": "ok"}

@app.post("/transcript")
def transcript():
    data = request.get_json(silent=True) or {}
    url = data.get("url")
    if not url:
        return jsonify({"error": "url is required"}), 400

    video_id = get_video_id(url)
    if not video_id:
        return jsonify({"error": "could not parse YouTube video id"}), 400

    try:
        api = YouTubeTranscriptApi()
        fetched = api.fetch(video_id)
        result = [
            {"start_sec": snippet.start, "text": snippet.text}
            for snippet in fetched
        ]
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 502

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)