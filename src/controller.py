"""
Controller
"""

import time
from math import ceil

import cv2
from omegaconf import DictConfig

from lib.button import Button
from lib.camera import Camera
from lib.display import Display
from lib.printer import Printer
from lib.processor import Processor


class Controller:
    """
    Controls functionalities of components
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg
        self._button: Button = Button(self._cfg.button)
        self._camera: Camera = Camera(self._cfg.camera)
        self._display: Display = Display(self._cfg.display)
        self._printer: Printer = Printer(self._cfg.printer)
        self._processor: Processor = Processor(self._cfg.processor)

        self._countdown_s = max(0, self._cfg.get("countdown_s", 0))

    def idle(self) -> bool:
        """
        Idle state waiting for button signal
        """

        while not self._button.get_state():
            # While button is not pressed, show camera
            frame = self._camera.capture()
            frame = self._processor.process(frame, get_cv2=True)
            self._display.show_frame(frame)

        return True

    def countdown(self) -> None:
        """
        Countdown logic

        """

        start_time = time.time()
        elapsed_time = time.time() - start_time

        while elapsed_time < self._countdown_s:
            frame = self._camera.capture()
            frame = self._processor.process(frame, get_cv2=True)
            seconds_elapsed = str(ceil(self._countdown_s - elapsed_time))
            self._display.show_frame(frame, text=seconds_elapsed)
            elapsed_time = time.time() - start_time

    def capture(self) -> None:
        """
        Capture logic
        """

        frame = self._camera.capture()
        frame = self._processor.process(frame, get_cv2=True)
        frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)  # rotate to print
        self._printer.image(frame, self._cfg.max_width)
        self._printer.cut()

    def cleanup(self) -> None:
        """
        Resource cleanup
        """

        print("clean up")
