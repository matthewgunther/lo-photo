import os
import time
from math import ceil
from typing import List

from omegaconf import DictConfig

IS_LINUX = os.name == "posix"
if not IS_LINUX or True:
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

        self._camera = Camera(self._cfg.camera)
        self._display = Display(self._cfg.display)
        self._processor = Processor(self._cfg.processor)

        if not IS_LINUX or True:
            self._printer = Printer(self._cfg.printer)
            self._button = Button(self._cfg.button)
            self._printer.open()
            self._camera.open()

    def get_final_photos(self, frame, max_height = 500) -> List[cv2.Mat]:
        print("print photo")

        photos = list()


        frame = self._processor.transform(
            frame, self._cfg.printer.get("transform")
        )
        frame = self._processor.resize(
            frame, self._cfg.printer.get("resize")
        )

        # frame = frame[: frame.shape[0] - 100, : frame.shape[1]]
        # frame = frame[100: frame.shape[0], : frame.shape[1]]
        # frame = self._processor.crop(frame, self._cfg.printer.get("crop"))


        frame = self._processor.image_logic(
            frame, self._cfg.processor.get("images_logic")
        )
        frame = self._processor.add_images(
            frame, self._cfg.processor.get("images_overlay")
        )

        # photos.append(frame)

        from math import floor, ceil
        for x in range(floor(frame.shape[0] / max_height)):
            photos.append(
                frame[x * max_height: (x + 1) * max_height, :, :]
            )
        photos.append(frame[floor(frame.shape[0] / max_height) * max_height :, :, :])

        return photos








        # self._printer.image(frame, self._cfg.max_width)
        # # TODO: Add date
        # #
        # for i in (self._cfg.processor.get("images_after", tuple())):
            
        #     image = process_image(i)
        #     self._printer.image(image)


        # self._printer.text("--- Date!! ---")
        # self._printer.cut()

    def _capture(self) -> None:

        try:
            start_time = time.time()
            while True:
                elapsed_time = time.time() - start_time
                frame = self._camera.capture()

                if elapsed_time >= K_COUNTDOWN_LENGTH:

                    # frame = self._processor.transform(
                    #     frame, self._cfg.printer.get("transform")
                    # )
                    # frame = self._processor.resize(
                    #     frame, self._cfg.printer.get("resize")
                    # )
                    # frame = self._processor.crop(frame, self._cfg.printer.get("crop"))

                    # frame = self._processor.add_images(
                    #     frame, self._cfg.processor.get("images_overlay")
                    # )

                    #photos = self.get_final_photos(frame)
                    #for p in photos:
                    #    self._printer.image(p, self._cfg.max_width)

                    frame = self._processor.process(frame, get_cv2=True)

                    self._printer.image(frame, self._cfg.max_width)
                    # # TODO: Add date
                    # #
                    # for i in (self._cfg.processor.get("images_after", tuple())):
                        
                    #     image = process_image(i)
                    #     self._printer.image(image)

                    #self._printer.cut()
                    #self._printer.text("--- Loser Loser Loser ---")
                    #self._printer.text("       take 2 shots         ")
                    self._printer.cut()
                    break
                else:
                    seconds_elapsed = str(ceil(K_COUNTDOWN_LENGTH - elapsed_time))
                    #frame = self._processor.transform(
                    #    frame, self._cfg.display.get("transform")
                    #)
                    surface = self._processor.process(frame)
                    self._display.show_frame(surface, text=seconds_elapsed)

        except KeyboardInterrupt:
            print("Caught KeyboardInterrupt")

    def run(self) -> None:
        """
        Run main loop.
        """
        from time import time

        try:
            prev_button_state = self._button.get_state()
            while True:

                start = time()

                frame = self._camera.capture()

                print("frame shape", frame.shape)

                # cv2.imwrite("/tmp/photo.png", frame)

                #frame = self._processor.transform(
                #    frame, self._cfg.display.get("transform")
                #)
                
                surface = self._processor.process(frame)
                self._display.show_frame(surface)

                # If button pressed ON
                button_state = self._button.get_state()
                if button_state and not prev_button_state:
                    self._capture()

                prev_button_state = button_state

                elapsed = time() - start
                print("FPS:", 1 / elapsed)

        except KeyboardInterrupt:
            print("Caught KeyboardInterrupt")
