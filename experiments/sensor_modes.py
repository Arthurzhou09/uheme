"""
check supported sensor modes
"""
from picamera2 import Picamera2, Preview
from libcamera import controls
from pprintpp import pprint as pp
import time
from pprint import pprint


picam2 = Picamera2()
modes = picam2.sensor_modes
pprint(modes)