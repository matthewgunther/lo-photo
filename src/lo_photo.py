from omegaconf import DictConfig

from PIL import Image
import qrcode
import os



from picamera2 import Picamera2
import cv2

class Camera:
    """
    Camera controller
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        self._camera = Picamera2()
        self._camera.configure(
            self._camera.create_still_configuration()
        )

    def __del__(self):
        self._camera.stop()
    
    def open(self) -> None:
        self._camera.start()

    def capture(self) -> cv2.Mat:
        return self._camera.capture_array()



from escpos.printer import Usb
from escpos.exceptions import DeviceNotFoundError
    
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

    def __del__(self):
        self._printer.close()

    def open(self):
        """
        Try to open printer. Catch exception
        """
        try:
            self._printer.open()
        except DeviceNotFoundError:
            print("ERROR: Printer failed to open")



import pygame

class Display:
    """
    Display controller
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        if self._cfg.get("environ_display"):
            os.environ["DISPLAY"] = self._cfg.environ_display  # Set display to be HDMI output


        pygame.init()
        pygame.display.init()
        pygame.mouse.set_visible(False)

        self._font = pygame.font.Font(None, 200)  # None uses default font

        self._display = pygame.display.set_mode(
            (self._cfg.width, self._cfg.height),
            pygame.FULLSCREEN | pygame.NOFRAME | pygame.HWSURFACE | pygame.DOUBLEBUF
        )

    def __del__(self):
        pygame.quit()

    def show_frame(self, frame: cv2.Mat) -> None:
       
        frame = cv2.resize(frame, (self._cfg.width, self._cfg.height))
        surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        self._display.blit(surface, (0, 0))
        pygame.display.update()


class ImageProcessor:
    """
    Image processor
    """

    def __init__(self, cfg: DictConfig):
        self.cfg = cfg



class Button:
    """
    Button controller
    """

    def __init__(self, cfg: DictConfig):
        self.cfg = cfg



class LoPhoto:
    """
    Primary controller
    """

    def __init__(self, cfg: DictConfig):
        self.cfg = cfg

        self.printer = Printer(self.cfg.printer)
        self.camera = Camera(self.cfg.camera)
        self.display = Display(self.cfg.display)

        self.startup()


    def startup(self):
        print("startup") 
        self.printer.open()
        self.camera.open()

    def run(self) -> None:
        """
        Run main loop.
        """
        

        print("hi!")
        try:
            while True:
                frame = self.camera.capture()
                self.display.show_frame(frame)
        except KeyboardInterrupt:  
            print("Caught KeyboardInterrupt")
