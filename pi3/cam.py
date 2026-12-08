"""
activate pi3: source ~/pi3/bin/activate

Run this script and keyboard interupt to preview
"""
from picamera2 import Picamera2, Preview
import time
from argparse import ArgumentParser
import time
from datetime import datetime
import os

def paser():
    p = ArgumentParser()
    p.add_argument("--no-image", action="store_true", help = "don't give opttion to take image, default false.")
    p.add_argument("--fps", type=int, default=30, help = "fps for preview and image capture")
    p.add_argument("--exposure", type=int, default=3000, help = "exposure time in us for preview and image capture")
    return p.parse_args()
args = paser()


# start camera stuff
picam2 = Picamera2()
frame_us = round(1e6 / args.fps) #encoder supports 1080p30, so resolution is downscaled <= 60 fps effective frame rate

#common 
controls = {
    "FrameDurationLimits": (frame_us, frame_us),
    "AeEnable": False,             
    "ExposureTime": args.exposure,  
}

# Image snapshot setting
camera_config = picam2.create_still_configuration(
    main={'size': (1280, 720), 'format': 'YUV420'},
    sensor={"output_size": (1536, 864), "bit_depth": 10},
    controls=controls,
)
# preview window settings
preview_config = picam2.create_preview_configuration(
    main={"size": (1280, 720), "format": "XBGR8888"},
    sensor={"output_size": (1536, 864), "bit_depth": 10},
    controls=controls,
)

picam2.configure(preview_config)
if os.environ.get('DISPLAY'):
    picam2.start_preview(Preview.QTGL)
else:
    print("No DISPLAY env variable, using NULL preview")
    picam2.start_preview(Preview.NULL)
picam2.start()

try:
    while True:
        if not args.no_image:
            input("Press Enter to take a picture...")
            name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            picam2.switch_mode_and_capture_file(camera_config, name)
            print(f"saved to {name}")
            time.sleep(1) # give time to save image before next preview frame
        else:
            time.sleep(1)

except KeyboardInterrupt as e:
    print("Keyboard interupt, exiting...")

picam2.stop_preview()
picam2.stop()
picam2.close()
