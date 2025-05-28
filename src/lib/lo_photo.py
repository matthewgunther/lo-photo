import os
import time
from math import ceil

from omegaconf import DictConfig

from .button import Button
from .camera import Camera
from .display import Display
from .helpers import *
from .printer import Printer
from .processor import Processor, process_image

K_COUNTDOWN_LENGTH = 3


class LoPhoto:
    """
    Primary controller
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        self._printer = Printer(self._cfg.printer)
        self._camera = Camera(self._cfg.camera)
        self._display = Display(self._cfg.display)
        self._button = Button(self._cfg.button)
        self._processor = Processor(self._cfg.processor)

        self._printer.open()
        self._camera.open()

    def _capture(self) -> None:

        try:
            start_time = time.time()
            while True:
                elapsed_time = time.time() - start_time
                frame = self._camera.capture()

                if elapsed_time >= K_COUNTDOWN_LENGTH:
                    print("print photo")


                    frame = self._processor.transform(
                        frame, self._cfg.printer.get("transform")
                    )
                    frame = self._processor.resize(
                        frame, self._cfg.printer.get("resize")
                    )
                    frame = self._processor.crop(frame, self._cfg.printer.get("crop"))

                    frame = self._processor.add_images(
                        frame, self._cfg.processor.get("images_overlay")
                    )

                    self._printer.image(frame, self._cfg.max_width)
                    # TODO: Add date
                    #
                    for i in (self._cfg.processor.get("images_after", tuple())):
                        
                        image = process_image(i)
                        self._printer.image(image)


                    self._printer.text("--- Date!! ---")
                    self._printer.cut()
                    break
                else:
                    seconds_elapsed = str(ceil(elapsed_time))
                    frame = self._processor.transform(
                        frame, self._cfg.display.get("transform")
                    )
                    self._display.show_frame(frame, text=seconds_elapsed)

        except KeyboardInterrupt:
            print("Caught KeyboardInterrupt")

    def run(self) -> None:
        """
        Run main loop.
        """

        print("hi!")
        try:
            prev_button_state = self._button.get_state()
            while True:

                frame = self._camera.capture()

                frame = self._processor.transform(
                    frame, self._cfg.display.get("transform")
                )

                self._display.show_frame(frame)

                # If button pressed ON
                button_state = self._button.get_state()
                if button_state and not prev_button_state:
                    print("button pressed!!!")

                    self._capture()

                prev_button_state = button_state

        except KeyboardInterrupt:
            print("Caught KeyboardInterrupt")
