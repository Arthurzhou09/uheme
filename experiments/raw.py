"""
Capture raw frames with no/minimal encoding. This can act as a reference for the testing against other data capture methods. I suspect saving raw frames without any encoding will not be sustainable in the long run:
    [2026/11/23] - 10 seconds, frames = 60, buffer = 6, outputsize/sensorsize = 2304, 1296.
        - suspect the write is too high for the microSD.
        - 2304 x 1296 * 2bytes = 5.98MB per frame, 60fps = 358.8MB/s, 10 seconds = 3.588GB.
        - Actual file is only 900 MB, so card is not able to keep up with write speed (see readspeed.sh for microSD speed test).
    [2026/11/27] - sensor mode was not pinned in the run above, so the raw size may not have been 2304 x 1296.
    https://forums.raspberrypi.com/viewtopic.php?t=347335
        - sensor mode is now pinned with --width/--height
        - expected/dropped frames now come from the per-frame timestamp (pts) file, not duration * fps.
        - preview removed by default so it does not cost frames during loss tests (--preview to turn it back on). Uses H264.
        - H264 hardware encoder on the pi4 is rated at 1080 30fps. TO get 60fps, we need to reduce the resolution.
    [2026/12/01] - raw saves uncompressed YUV420 ("Null" encoder) from the main stream. I think this is a more fair comparison that isolates to the encoder performance. It's probably stupid to save bayer frames and we can run the readspeed.sh to show that.
        - sensor mode is 1536x864 (binned centre crop, 120 fps max); main is scaled to 1280, 720 (default, h264 60fps allowed since it supprots 1080p30).
        - lock the exposure/gain/Autowhitebalance. -> in the real design, should just let the pi choose the optimal options.
        - 1280x720 YUV420 @ 60fps ~ 83 MB/s: write to /dev/shm or SSD, not microSD.
"""
import time
import os
from pprint import *
import numpy as np
from picamera2 import Picamera2, Preview
from picamera2.encoders import Encoder, H264Encoder
from picamera2.outputs import FileOutput
from argparse import ArgumentParser

EXPERIMENT_NAME = "raw_capture"
SCRATCH = "/home/uheme/bme470/scratch" # this will not work, so run "raw" just for numbers to put in report
#"/dev/shm"  #Even the dev/shm is not ideal for long runs, I would use external ssd.

p = ArgumentParser()
p.add_argument("--duration", type=int, default=30, help="Duration of the capture in seconds")
p.add_argument("--frames", type=int, default=60, help="Frames per second to capture") 
p.add_argument("--buffer", type=int, default=12, help="Sets of buffers (one for each stream) are allocated for camera use. Tradeoff between memory and smoothness/dropped frames.")
p.add_argument("--encoder", choices=["raw", "h264"], default="raw", help="encodeer type")
p.add_argument("--width", type=int, default=1280, help="Output width")
p.add_argument("--height", type=int, default=720, help="Output height") 
p.add_argument("--bitrate", type=int, default=10_000_000, help="H.264 bitrate in bits/s (h264 only)")
p.add_argument("--exposure", type=int, default=3000, help="Fixed exposure in us") 
p.add_argument("--preview", action="store_true", help="Show a QTGL preview (costs CPU/GPU, can cause drops)")
args = p.parse_args()

frame_us = round(1/args.frames*10**6)
args_str = "_".join(
    f"{key}_{value}" for key, value in vars(args).items()
)

if args.encoder == "raw":
    encode_stream, encoder, ext = "main", Encoder(), "yuv" 
else:
    encode_stream, encoder, ext = "main", H264Encoder(bitrate=args.bitrate), "h264"

output = f"{SCRATCH}/{EXPERIMENT_NAME}"
os.makedirs(output, exist_ok=True)
filename = f"{output}/{args_str}.{ext}"
pts_filename = f"{output}/{args_str}_pts.txt"

# Start
picam2 = Picamera2()

config = picam2.create_video_configuration(
    main={"size": (args.width, args.height), "format": "YUV420"},
    sensor={"output_size": (1536, 864), "bit_depth": 10},  # 1536x864 mode: 2x2 binned centre crop, up to 120 fps. print Picamera2().sensor_modes to see.
    encode=encode_stream,
    controls={"FrameDurationLimits": (frame_us, frame_us),
              "AeEnable": False, "ExposureTime": args.exposure,   
              "AnalogueGain": 1.0, "AwbEnable": False},
    buffer_count=args.buffer,
)
picam2.configure(config)

cfg = picam2.camera_configuration()
# Check these: libcamera may adjust size/format to the closest supported mode. 
print(f"sensor: {picam2.camera_configuration()['sensor']}")
print(f"raw: {picam2.camera_configuration()['raw']}")
print(f"main: {picam2.camera_configuration()['main']}") 

if args.preview:
    picam2.start_preview(Preview.QTGL, width=600, height=500)

# one ms per frame saved. Use to find dropped frames.
out = FileOutput(filename, pts=pts_filename) #PTS is metadata stored with media frames. When to show a frame (disply order comapred to decoding order). I think this means that resulting videos may not ACTUALLY have this framerate depending on how the encoder works. 
picam2.start_recording(encoder, out)

# check the actual camera settings when recording starts
time.sleep(1)
md = picam2.capture_metadata() # you would expect: (784, 456, 3072 1728) with frame duration same as the set one.
print("FrameDuration", md["FrameDuration"], "ScalerCrop", md["ScalerCrop"])

time.sleep(args.duration)
picam2.stop_recording()

# frames from timestamps
ts = np.loadtxt(pts_filename, comments="#", ndmin=1) #
period_ms = 1000 / args.frames
intervals = np.diff(ts)
expected = int(round((ts[-1] - ts[0]) / period_ms)) + 1 
dropped = int(np.sum(np.maximum(np.round(intervals / period_ms) - 1, 0))) 
actual_fps = (len(ts) - 1) / ((ts[-1] - ts[0]) / 1000)

print(f"{os.path.basename(__file__)} completed:")
print([(key, value) for key, value in vars(args).items()])
print(f"Frames written:  {len(ts)}")
print(f"Expected frames (pts span): {expected}")
print(f"Dropped frames (pts gaps):{dropped}  ({100 * dropped / expected:.2f} %)")
print(f"Actual frame rate: {actual_fps:.2f} fps (requested {args.frames})")
print(f"Ideal expected (dur * fps): {args.duration * args.frames}")

# Raw. cross-check frame count from file size (framesize includes stride padding)

raw_framesize = cfg["main"]["framesize"] 
file_size = os.path.getsize(filename)
print(f"Frames calcuated from file size: {file_size // raw_framesize} "
        f"(remainder {file_size % raw_framesize} bytes, expected is 0)")
print(f"Data rate written: {file_size / ((ts[-1] - ts[0]) / 1000) / 1e6:.1f} MB/s"
        if len(ts) > 1 else "")

"""
mkvmerge -o out.mkv --timecodes 0:<file_pts.txt> <file.h264> for remaking with real time codes

ffmpeg -f rawvideo -pixel_format yuv420p -video_size 1280x720 -framerate 60 "<name>.yuv" -c:v libx264 -crf 10 nominal.mp4
"""