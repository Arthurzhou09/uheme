"""
Streaming video from the Raspberry Pi camera to MediaMTX using rtsp. It can be distirbuted to a webpage after.
"""
import time

from picamera2 import Picamera2
from picamera2.encoders import H264Encoder
from picamera2.outputs import PyavOutput
from libcamera import controls
from picamera2.devives.imx708 import Imx708
FRAME_RATE = 56

with Imx708() as sensor:
    sensor.set_sensor_hdr_mode(False)
    
pc2  = Picamera2()
config = pc2.create_video_configuration(
    main={
        "size": (1960, 1080),
        "format": "YUV420",
    },
    #sensor={"output_size": (1536, 864), "bit_depth": 10},
    controls={
        "FrameRate": FRAME_RATE,
    },
)

pc2.configure(config)


# one key frame/second
# "sequence headers contain information a decoder needs to interpret the compressed video correctly"
encoder = H264Encoder(bitrate=5_000_000, 
                      iperiod = FRAME_RATE,
                      repeat=True,) 

# MediaMTX socket - check the medaimtx.yml for port and paths
output = PyavOutput(
                    "rtsp://127.0.0.1:8554/cam",
                     format="rtsp"
                    )
try:
    print("Starting camera stream to MediaMTX")
    pc2.start_recording(encoder, output)
    pc2.set_controls({"AfMode": controls.AfModeEnum.Continuous})

    while True:
        time.sleep(1) # change depending on compute
except KeyboardInterrupt:
    pass

finally:
    pc2.stop_recording()
    pc2.close()
