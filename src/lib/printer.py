import cv2
from escpos.exceptions import DeviceNotFoundError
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
        # self._printer.set(align=self._cfg.align)
        self._printer.set(align="center")

    def __del__(self):
        self._printer.close()

    def open(self) -> bool:
        """
        Try to open printer. Catch exception
        """
        try:
            self._printer.open()
        except DeviceNotFoundError:
            print("ERROR: Printer failed to open")
            return False
        return True

    def text(self, text: str) -> None:
        self._printer.textln(text)

    def cut(self) -> None:
        self._printer.cut()

    def image(self, frame: cv2.Mat, width: int | None = None) -> None:

        print("printing:", frame.shape)

        input_path = "/tmp/lo_photo_image_input.png"
        output_path = "/tmp/lo_photo_image_output.png"
        # input_path = "/home/mjg/dev/lo-photo/photos/lo_photo_image_input.png"
        # output_path = "/home/mjg/dev/lo-photo/photos/lo_photo_image_output.png"
        cv2.imwrite(input_path, frame)

        with Image.open(input_path) as image:
            if width is not None:
                image = resize_image_pillow(image, width)
            # Convert to grayscale
            image = image.convert("L")

            image.save(output_path)

        self._printer.image(
            output_path,
            impl="graphics",
            # high_density_vertical=True,
            # high_density_horizontal=True,
            fragment_height=400,
        )
