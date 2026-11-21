"""
Runs on the laptop. Talks to MediaMTX on the Pi over Tailscale:
- control API (:9997) to turn recording on/off
  https://mediamtx.org/docs/features/control-api
- playback server (:9996) to list/download recordings stored on the Pi
  https://mediamtx.org/docs/features/playback
"""
import json
import urllib.request

from flask import Flask, request

PI = "http://100.88.126.16"
API = f"{PI}:9997/v3/config/paths/patch/cam"
PLAYBACK_LIST = f"{PI}:9996/list?path=cam"

app = Flask(__name__, static_folder="viewer", static_url_path="")


@app.get("/")
def index(): #home page
    return app.send_static_file("index.html")

# handle HTTP POST requests - occurs when the record button is clicked on the webpage
@app.post("/api/record")
def record():
    body = json.dumps({"record": request.json["on"]}).encode()
    urllib.request.urlopen(urllib.request.Request(API, data=body, method="PATCH"))
    return {"recording": request.json["on"]}

# list pi3 recordings: url downloads the segment as mp4
@app.get("/api/recordings")
def recordings():
    try:
        with urllib.request.urlopen(PLAYBACK_LIST) as resp:
            return json.load(resp)[::-1] # return newest first
    except Exception: 
        return []

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
