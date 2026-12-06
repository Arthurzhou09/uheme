# TO Use

Set up with Tailscale. Need wifi...
1. start up mediamtx on the pi3
```bash
./ mediamtx
```
2. In a new terminal, run `stream.py`
```bash
python src/stream.py
```

3. Load `rtsp://127.0.0.1:8554/cam` for livestream

4. On laptop run `pi3/server.py`


# Useful commands

List sensors and their modes
```bash
rpicam-hello --list-cameras
```