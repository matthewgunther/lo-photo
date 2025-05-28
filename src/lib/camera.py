import cv2
from omegaconf import DictConfig
from picamera2 import Picamera2


class Camera:
    """
    Camera controller
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        self._camera = Picamera2()
        self._camera.configure(self._camera.create_still_configuration())

    def __del__(self):
        self._camera.stop()

    def open(self) -> None:
        self._camera.start()

    def capture(self) -> cv2.Mat:
        return self._camera.capture_array()
