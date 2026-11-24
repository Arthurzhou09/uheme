"""
Capture raw frames with no/minimal encoding. This can act as a reference for the testing against other data capture methods. I suspect saving raw frames without any encoding will not be sustainable in the long run:
    [2026/11/23] - 10 seconds, frames = 60, buffer = 6, outputsize/sensorsize = 2304, 1296.
        - suspect the write is too high for the microSD. 
        - 2304 x 1296 * 2bytes = 5.98MB per frame, 60fps = 358.8MB/s, 10 seconds = 3.588GB.
        - Actual file is only 900 MB, so card is not able to keep up with write speed (see readspeed.sh for microSD speed test).
"""
import time
import os
from picamera2 import Picamera2, Preview
from picamera2.encoders import Encoder
from argparse import ArgumentParser

EXPERIMENT_NAME = "raw_capture"
SCRATCH = "/home/uheme/bme470/scratch"

p = ArgumentParser()
p.add_argument("--duration", type=int, default=20, help="Duration of the capture in seconds")
p.add_argument("--frames", type=int, default=60, help="Frames per second to capture")
p.add_argument("--buffer", type=int, default=6, help="Sets of buffers (one for each stream) are allocated for camera use. Tradeoff between memory and smoothness/dropped frames.")
args = p.parse_args()

frames = round(1/args.frames*10**6)
args_str = "_".join(
    f"{key}_{value}" for key, value in vars(args).items()
)
filename = f"{args_str}.raw"

# Start
picam2 = Picamera2()
config = picam2.create_video_configuration(
    main={"size": (640, 360), "format": "YUV420"},
    raw={"format": "SBGGR16"}, 
    #raw={"size": (2304, 1296), "format": "SBGGR16"}, for full stream control
   #sensor={"output_size": (2304, 1296), "bit_depth": 10},
    encode="raw",
    controls={"FrameDurationLimits": (frames, frames)},
    buffer_count=args.buffer,
)
picam2.configure(config)
print(picam2.camera_configuration())

encoder = Encoder()
picam2.start_preview(Preview.QTGL,width=600, height=500)

output = f"{SCRATCH}/{EXPERIMENT_NAME}"
os.makedirs(output, exist_ok=True)
picam2.start_recording(encoder, f"{output}/{filename}")

time.sleep(args.duration)
picam2.stop_recording() 

raw_framesize = picam2.camera_configuration()["raw"]["framesize"]
file_size = os.path.getsize(f"{output}/{filename}")
raw_frames = file_size // raw_framesize

print(f"{os.path.basename(__file__)} completed:")
print([(key, value)for key, value in vars(args).items()])
print(f"Camera Configuration: {picam2.camera_configuration()}")
print(f"Raw Frames: {encoder.frames_encoded} \n"
      f"Expected Frames: {args.duration * args.frames} \n"
      f"Frames Dropped: {(args.duration * args.frames - encoder.frames_encoded)} \n"
      f"Frames calculated from file: {raw_frames}")