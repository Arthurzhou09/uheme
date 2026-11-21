"""
activate pi3: source ~/pi3/bin/activate
"""
from picamera2 import Picamera2, Preview
import time

picam2 = Picamera2()
print("HEERERERE")
camera_config = picam2.create_preview_configuration()
print("config created")
picam2.configure(camera_config)
print("COINGIF IS SET")
picam2.start_preview(True)
print("DRM IS MADDE")
picam2.start("started")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    pass
finally:
    picam2.stop()

