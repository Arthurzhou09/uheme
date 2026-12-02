"""
activate pi3: source ~/pi3/bin/activate

Run this script and keyboard interupt to preview
"""
from picamera2 import Picamera2, Preview
import time

picam2 = Picamera2()

frame_us = round(1e6 / 60) #encoder supports 1080p30, so resolution is downscaled for 60 fos effective frame rate

# you can play around with the autofocus and exposure settings. Nothing is set here
camera_config = picam2.create_preview_configuration()
preview_config = picam2.create_preview_configuration(
    main={"size": (1280, 720), "format": "XBGR8888"},
    sensor={"output_size": (1536, 864), "bit_depth": 10},
    controls={"FrameDurationLimits": (frame_us, frame_us)},
)
picam2.configure(camera_config)

picam2.configure(camera_config)
picam2.start_preview(True)

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    picam2.stop()

