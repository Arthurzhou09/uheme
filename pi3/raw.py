import time
from picamera2 import Picamera2
from picamera2.encoders import Encoder

picam2 = Picamera2()
main = {'size': (640, 360), 'format': 'YUV420'}
raw = {'format': 'SBGGR16'}
sensor = {'output_size': (2304, 1296), 'bit_depth': 10}
controls = {'FrameRate': 60}
config = picam2.create_video_configuration(main, raw=raw, sensor=sensor, encode='raw',
                                           controls=controls, buffer_count=32)
picam2.configure(config)

encoder = Encoder()
picam2.start_recording(encoder, "output.raw")

time.sleep(20)

picam2.stop_recording()