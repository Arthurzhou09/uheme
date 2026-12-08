# Setup SSH
Use Tailscale to allow remote acess when on different networks.
Ask Arthur for Pi taillscale invite. Once set up you can ssh into the pi using tailscale:
```bash
ssh uheme@100.95.35.73 #The ip can be found on your tailscale account
password: uheme
```

# Overview of UI
- The UI runs on a flask server `server.py`. It displays the HTML configs and reads streams to display as a live feed `reader.js`. 
- `stream.py` communicates with MediaMTX to publish the H264 encoded video over RTSP.
- We use MediaMTX to publish streams to the UI and send read requests to the PI to download saved H.264 videos.

# To use the UI:
Follow the order of instructions.

1. start up mediamtx on the pi3
```bash
/home/mediamtx_v1.22.1_linnux_arm64/mediamtx
```
2. On the pi, in a new terminal, run `stream.py`. You should use the global python environmnet on the pi.
```bash
python pi3/stream.py
```
3. On your local device run 
```bash
python viewer/server.py
```

# Useful commands
List sensors and their modes
```bash
rpicam-hello --list-cameras
```