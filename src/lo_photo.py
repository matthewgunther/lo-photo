from omegaconf import DictConfig

from escpos.printer import Usb
from escpos.exceptions import DeviceNotFoundError
from PIL import Image
import qrcode
import os


class LoPhoto:
    """
    Primary controller
    """

    def __init__(self, cfg: DictConfig):
        self.cfg = cfg

        self.printer = Usb(
            int(self.cfg.printer.vendor_id, 16),
            int(self.cfg.printer.product_id, 16),
        )
        self.startup()

    def open_printer(self):
        """
        Try to open printer. Catch exception
        """
        try:
            self.printer.open()
        except DeviceNotFoundError:
            print("ERROR: Printer failed to open")

    def startup(self):
        print("startup") 
        self.open_printer()

    def run(self) -> None:
        """
        Run main loop.
        """
        print("hi!")

        
