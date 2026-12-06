"""
Runs on the laptop. Talks to MediaMTX on the Pi over Tailscale:
- control API (:9997) to turn recording on/off
  https://mediamtx.org/docs/features/control-api
- playback server (:9996) to list/download recordings stored on the Pi
  https://mediamtx.org/docs/features/playback
"""
import json
import math
import shutil
import urllib.request

from flask import Flask, request

#PI = "http://100.88.126.16"  
PI = "http://100.95.35.73" # when we set up on Uoft Wifi
API = f"{PI}:9997/v3/config/paths/patch/cam"

#playback: yes
#playbackAddress: :9996
# the server provides an endpoint to list recordings 
#http://localhost:9996/list?path=[mypath]&start=[start]&end=[end]
# see: https://mediamtx.org/docs/features/playback
PLAYBACK_LIST = f"{PI}:9996/list?path=cam"

# static files (index.html, reader.js) live next to this file, in viewer/
app = Flask(__name__, static_folder=".", static_url_path="")


@app.get("/")
def index(): #home page
    return app.send_static_file("index.html")

# handle HTTP POST requests - occurs when the record button is clicked on the webpage
@app.post("/api/record")
def record():
    body = json.dumps({"record": request.json["on"]}).encode()
    urllib.request.urlopen(urllib.request.Request(
        API, data=body, method="PATCH",
        headers={"Content-Type": "application/json"},
    ))
    return {"recording": request.json["on"]}

# list pi3 recordings: url downloads the segment as mp4
@app.get("/api/recordings") 
def recordings():
    try:
        with urllib.request.urlopen(PLAYBACK_LIST) as resp:
            body = resp.read().decode()
            d = json.loads(body)[::-1] # show newest first
            return {"files": d[0:4],
                    "nfiles": len(d)} 
    except Exception: # Pi unreachable, or no recordings yet (MediaMTX error)
        return {"files": [], "nfiles": 0}

@app.get("/storage")
def storage():
    total, used, _ = shutil.disk_usage("/")
    total_mb =total / (1024**2)
    used_mb = used /(1024**2)
    return f'"{used_mb:.2f}/{total_mb:.2f}"'

    
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
