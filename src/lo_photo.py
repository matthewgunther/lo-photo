from omegaconf import DictConfig

import qrcode
import os


import cv2

from PIL import Image
import numpy as np
# helpers

def resize_image_pillow(image: Image, width: int) -> Image:
    aspect_ratio = image.height / image.width
    new_height = int(width * aspect_ratio)

    image_resized = image.resize((width, new_height), Image.LANCZOS)
    return image_resized



def resize_image_cv2(image: cv2.Mat, width: int) -> cv2.Mat:
    aspect_ratio = image.shape[0] / image.shape[1]
    new_height = int(width * aspect_ratio)

    image_resized = cv2.resize(image, (width, new_height))
    return image_resized





def clean_png_for_opencv(png_path):
    img = Image.open(png_path)
    img = img.convert("RGBA")  # Ensure it has alpha if needed
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGBA2BGRA)






    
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
    
from PIL import Image
import cv2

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
        self._printer.set(align='center')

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

    def image(self, frame: cv2.Mat, width: int) -> None:

        width = 600


        input_path = "/tmp/lo_photo_image_input.png"
        output_path = "/tmp/lo_photo_image_output.png"
        #input_path = "/home/mjg/dev/lo-photo/photos/lo_photo_image_input.png"
        #output_path = "/home/mjg/dev/lo-photo/photos/lo_photo_image_output.png"
        cv2.imwrite(input_path, frame)

        with Image.open(input_path) as image:
            image = resize_image_pillow(image, width)
            # Convert to grayscale
            image = image.convert("L")
            
            image.save(output_path)

        self._printer.image(
            output_path,
            impl="graphics",
            # high_density_vertical=True,
            # high_density_horizontal=True,
            # fragment_height=100,

        )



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

    def show_frame(self, frame: cv2.Mat, text: str = "") -> None:
       
        frame = cv2.resize(frame, (self._cfg.width, self._cfg.height))
        surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        self._display.blit(surface, (0, 0))

        if text:
            text_surface = self._font.render(text, True, (255, 0, 0))
            text_rect = text_surface.get_rect(center=(self._cfg.width/2, self._cfg.height/2))
            self._display.blit(text_surface, text_rect)

        pygame.display.update()


class Processor:
    """
    Image processor
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

    def add_images(self, image: cv2.Mat, cfg: DictConfig | None) -> cv2.Mat:
        
        if cfg is None:
            return image
        
        for c in cfg:
            # overlay = cv2.imread(c.path, cv2.IMREAD_UNCHANGED)
            overlay = clean_png_for_opencv(c.path)
            print("image shape:", overlay.shape)
            overlay = resize_image_cv2(overlay, c.width)


            if c.get("crop"):
                overlay = overlay[c.crop.y : c.crop.y + c.crop.get("height", overlay.shape[0]),
                                c.crop.x : c.crop.x + c.crop.get("width", overlay.shape[1])].copy()


            print("overlay shape:", overlay.shape)
            mask = overlay[:, :, 3] > 0

            print(overlay[:,:,3])

            image[c.y : c.y + overlay.shape[0], c.x : c.x + overlay.shape[1]][mask] = \
            overlay[:, :, :3][mask]

            print("image shape", image.shape)
            # print("image empty", image.empty())

            #from sys import exit
            #exit("done")
        return image
            

    def transform(self, image: cv2.Mat, cfg: DictConfig | None) -> cv2.Mat:

        if cfg is None:
            return image

        if cfg.get("rotate"):
            num_ninety = max(cfg.rotate.get("ninety", 0), 0) % 4
            if num_ninety:
                if cfg.rotate.get("clockwise", False):
                    image = cv2.rotate(image, cv2.ROTATE_90_CLOCKWISE)
                else:
                    image = cv2.rotate(image, cv2.ROTATE_90_COUNTERCLOCKWISE)

        if cfg.get("flip"):
            if cfg.get("vertical", False) and cfg.get("horizontal", False):
                image = cv2.flip(image, -1)
            elif cfg.flip.get("vertical", False):
                image = cv2.flip(image, 0)
            elif cfg.flip.get("horizontal", False):
                image = cv2.flip(image, 1)

        return image



    def crop(self, image: cv2.Mat, cfg: DictConfig | None) -> cv2.Mat:

        if cfg is None:
            return image

        try:
            return image[cfg.y : cfg.y + cfg.height, cfg.x : cfg.x + cfg.width]
        except ValueError:
            return image

    def resize(self, image: cv2.Mat, cfg: DictConfig | None) -> cv2.Mat:

        if cfg is None:
            return image

        try:
            aspect_ratio = image.shape[0] / image.shape[1]
            new_height = int(cfg.width * aspect_ratio)

            print("new height", new_height)
            print("width", cfg.width)
            return cv2.resize(image, (int(cfg.width), new_height))
        except ValueError:
            return image
        


import RPi.GPIO as GPIO

class Button:
    """
    Button controller
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self._cfg.pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    def get_state(self) -> bool:
        return GPIO.input(self._cfg.pin)

        


import time
from math import ceil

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

        print("startup") 
        self._printer.open()
        self._camera.open()

    def _capture(self) -> None:
        
        try:
            start_time = time.time()
            while True:
                elapsed_time = time.time() - start_time
                frame = self._camera.capture()

                #cv2.imshow("frame", frame)
                #cv2.waitKey(1)

                if elapsed_time >= K_COUNTDOWN_LENGTH:
                    print("print photo")

                    frame = self._processor.transform(frame, self._cfg.printer.get("transform"))
                    frame = self._processor.resize(frame, self._cfg.printer.get("resize"))
                    frame = self._processor.crop(frame, self._cfg.printer.get("crop"))

                    frame = self._processor.add_images(frame, self._cfg.processor.get("images"))

                    self._printer.image(frame, 600)
                    # TODO: Add date
                    self._printer.text("--- Date!! ---")
                    self._printer.cut()
                    break
                else:
                    seconds_elapsed = str(ceil(elapsed_time))
                    frame = self._processor.transform(frame, self._cfg.display.get("transform"))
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

                frame = self._processor.transform(frame, self._cfg.display.get("transform"))

                self._display.show_frame(frame)

                # If button pressed ON
                button_state = self._button.get_state()
                if button_state and not prev_button_state:
                    print("button pressed!!!")

                    self._capture()


                prev_button_state = button_state

        except KeyboardInterrupt:  
            print("Caught KeyboardInterrupt")
