"""
Printer
"""

import cv2
from escpos.printer import Usb
from omegaconf import DictConfig
from PIL import Image

from .helpers import *


class Printer:
    """
    Printer controller
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg
        self._printer = Usb(
            int(self._cfg.vendor_id, 16),
            int(self._cfg.product_id, 16),
        )
        self._printer.set(align="center")
        self._printer.open()

        self._image_input_path = "/tmp/lo_photo_image_input.png"
        self._image_output_path = "/tmp/lo_photo_image_output.png"

    def __del__(self):
        self._printer.close()
        print("Printer destructed")

    def text(self, text: str) -> None:
        """
        Print text
        """
        self._printer.textln(text)

    def cut(self) -> None:
        """
        Cut printed paper
        """
        self._printer.cut()

    def image(self, frame: cv2.Mat, width: int | None = None) -> None:
        """
        Print image
        """
        cv2.imwrite(self._image_input_path, frame)
        with Image.open(self._image_input_path) as image:
            if width is not None:
                image = resize_image_pillow(image, width)
            # Convert to grayscale
            image = image.convert("L")
            image.save(self._image_output_path)

        self._printer.image(
            self._image_output_path,
            impl="graphics",
            fragment_height=400,
        )
