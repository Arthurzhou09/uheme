"""
Sampling frequency test. Write to /dev/shm to avoid microSD write speed bottleneck from interferring with our test.

I expect this to be pretty consistant with the sensor mode 1536x864 (binned centre crop) at 120 fps. The raw sensor fps should be as expected, adn the downsize should not matter. test at 120 (2 x design) to give us a upper limit.
"""

import os, time
import numpy as np
from argparse import ArgumentParser
from picamera2 import Picamera2
from picamera2.encoders import Encoder
from picamera2.outputs import FileOutput

p = ArgumentParser()
p.add_argument("--frames", type=float, default=120)
p.add_argument("--exposure", type=int, default=5000) # us
p.add_argument("--duration", type=int, default=10) # be careful, /dev/shm is smaller size
p.add_argument("--n", type=int, default=5)
p.add_argument("--width", type=int, default=1280)
p.add_argument("--height", type=int, default=720)
p.add_argument("--buffer", type=int, default=12)
args = p.parse_args()

OUT = "/dev/shm/sampling_freq"
os.makedirs(OUT, exist_ok=True)
frame_us = round(1e6 / args.frames)

pi = Picamera2()
config = pi.create_video_configuration(
    main={"size": (args.width, args.height), "format": "YUV420"},
    sensor={"output_size": (1536, 864), "bit_depth": 10},
    controls={"FrameDurationLimits": (frame_us, frame_us),
              "AeEnable": False, "ExposureTime": args.exposure,
              "AnalogueGain": 1.0, "AwbEnable": False},
    buffer_count=args.buffer, 
)
pi.configure(config)
print(f"sensor: {pi.camera_configuration()['sensor']}")

res =[]
for i in range(args.n):
    out_base = f"{OUT}/{i}.yuv"
    pt_file = f"{OUT}/{i}_pts.txt"
    pi.start_recording(Encoder(), 
                       FileOutput("/dev/null", pts =pt_file))
    time.sleep(args.duration)
    pi.stop_recording()
    ts = np.loadtxt(pt_file, comments="#")
    span = (ts[-1] - ts[0])/1000
    iv = np.diff(ts)
    f = (len(ts) -1)/ span
    expected = int(round(span * args.frames)) + 1 
    res.append((len(ts), f, iv.std(), expected - len(ts)))
    
    print(f"run {i}: n={len(ts)} | f={f:.4f} fps | framejitter={iv.std():.3f} ms  dropped={expected - len(ts)}")

    try:
        os.remove(f"{pt_file}")   # free RAM
        os.remove(f"{out_base}")   # free RAM
    except Exception as e:
        print(f"ignoring: Error removing files: {e}")


n_all, f_all, jit_all, drop_all = np.array(res).T
print(f"\nn {n_all.mean():.1f} ± {n_all.std():.2f} | Target {args.frames} fps | Mean experimental_f = {f_all.mean():.3f} ± {f_all.std():.4f} fps"
      f"| Mean framejitter = {jit_all.mean():.3f} +- {jit_all.std():.3f}ms | Mean frames dropped = {drop_all.mean():.1f} (N={args.n})")