"""
Camera
"""

import cv2
from omegaconf import DictConfig

from picamera2 import Picamera2


from libcamera import Transform


class Camera:
    """
    Camera controller
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        self._camera = Picamera2()
        config = self._camera.create_video_configuration(
            main={"size": (1536, 864), "format": "BGR888"},
            transform=Transform(vflip=True),
        )
        self._camera.configure(config)
        self._camera.start()

    def __del__(self):
        self._camera.stop()
        print("Camera destructed")

    def capture(self) -> cv2.Mat:
        """
        Capture and return frame
        """
        return self._camera.capture_array()
