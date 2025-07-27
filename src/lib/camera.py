import cv2
from omegaconf import DictConfig

import os
IS_LINUX = os.name == "posix"
if not IS_LINUX or True:
    from picamera2 import Picamera2


from libcamera import Transform

class Camera:
    """
    Camera controller
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        if not IS_LINUX or True:
            self._camera = Picamera2()
            config = self._camera.create_video_configuration(
                main={"size": (1536, 864), "format": "BGR888"},
                transform=Transform(vflip=True)
            )
            self._camera.configure(config)
    def __del__(self):
        if not IS_LINUX:
            self._camera.stop()

    def open(self) -> None:
        self._camera.start()

    def capture(self) -> cv2.Mat:
        return self._camera.capture_array()
