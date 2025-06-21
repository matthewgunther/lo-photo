#!/home/mjg/dev/lo-photo/.venv/bin/python3


import os

os.environ["DISPLAY"] = ":0"


import time

import cv2
import numpy as np
import pygame

IS_LINUX = os.name == "posix"
if not IS_LINUX:
    import RPi.GPIO as GPIO
    from picamera2 import Picamera2

from escpos.printer import Usb
from PIL import Image, ImageDraw

# Use the detected USB Vendor and Product ID
VENDOR_ID = 0x04B8
PRODUCT_ID = 0x0E20

# Initialize the printer
printer = Usb(VENDOR_ID, PRODUCT_ID, 0)
import os

import qrcode
from escpos.printer import Usb
from PIL import Image


def old_resize_image(input_path, output_path, width=600):
    with Image.open(input_path) as img:
        # Calculate new height while maintaining aspect ratio
        aspect_ratio = img.height / img.width
        new_height = int(width * aspect_ratio)

        # Resize image
        img = img.convert("1")
        img_resized = img.resize((width, new_height), Image.LANCZOS)

        # Save resized image
        img_resized.save(output_path)


def resize_image(input_path, output_path, width=600):
    with Image.open(input_path) as img:
        # Calculate new height while maintaining aspect ratio
        aspect_ratio = img.height / img.width
        new_height = int(width * aspect_ratio)

        # Resize image and convert to grayscale
        img = img.convert("L")
        img_resized = img.resize((width, new_height), Image.LANCZOS)
        img_resized.save(output_path)

        # Apply halftone process
        # img_halftone = process_halftone(img_resized,
        #                               sample_size=1,  # Size of each cell
        #                               scale=0.6)         # Maximum dot size

        # Save processed image
        # img_halftone.save(output_path)


def process_halftone(img, sample_size=10, scale=5):
    """
    Convert image to halftone dots.

    Args:
        img: PIL Image in grayscale mode
        sample_size: Size of each cell containing a dot
        scale: Maximum radius of dots

    Returns:
        PIL Image with halftone effect
    """
    # Create output image (white background)
    out_width = img.width
    out_height = img.height
    output = Image.new("L", (out_width, out_height), 255)
    draw = ImageDraw.Draw(output)

    # Convert image to numpy array for easier processing
    img_array = np.array(img)

    # Process each cell
    for y in range(0, out_height, sample_size):
        for x in range(0, out_width, sample_size):
            # Get the average brightness of the cell
            cell = img_array[
                y : min(y + sample_size, out_height),
                x : min(x + sample_size, out_width),
            ]
            if cell.size > 0:
                brightness = np.mean(cell)

                # Calculate dot radius based on brightness
                # Darker areas (lower brightness) get larger dots
                radius = scale * (255 - brightness) / 255

                # Draw the dot
                if radius > 0:
                    center_x = x + sample_size // 2
                    center_y = y + sample_size // 2

                    # Draw a filled circle
                    draw.ellipse(
                        [
                            center_x - radius,
                            center_y - radius,
                            center_x + radius,
                            center_y + radius,
                        ],
                        fill=0,
                    )  # Black dots

    return output


class FisheyeDistorter:
    def __init__(self, distortion_coefficients=(-0.3, 0.1, 0.0, 0.0)):
        """
        Initialize the fisheye distorter.
        :param distortion_coefficients: Tuple of distortion coefficients (k1, k2, k3, k4).
        """
        self.D = np.array(distortion_coefficients, dtype=np.float32)

    def apply_fisheye(self, image):
        """
        Apply fisheye distortion to an input image.
        :param image: Input image (numpy array).
        :return: Distorted image.
        """
        h, w = image.shape[:2]

        # Camera matrix (assumed pinhole model)
        K = np.array([[w, 0, w / 2], [0, w, h / 2], [0, 0, 1]], dtype=np.float32)

        # Compute new camera matrix
        new_K = cv2.fisheye.estimateNewCameraMatrixForUndistortRectify(
            K, self.D, (w, h), np.eye(3), balance=0.0
        )

        # Generate remap matrices
        map1, map2 = cv2.fisheye.initUndistortRectifyMap(
            K, self.D, np.eye(3), new_K, (w, h), cv2.CV_16SC2
        )

        # Apply remap for fisheye effect
        fisheye_image = cv2.remap(image, map1, map2, interpolation=cv2.INTER_LINEAR)

        return fisheye_image


class HalftoneEffect:
    def __init__(self, dot_size=10, spacing=12):
        """
        Initialize the Halftone effect generator.
        :param dot_size: Maximum dot size.
        :param spacing: Distance between dots (grid size).
        """
        self.dot_size = dot_size
        self.spacing = spacing

    def apply_halftone(self, image):
        """
        Apply a halftone effect using dots.
        :param image: Input image (grayscale or color).
        :return: Halftone-dotted image.
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Create a blank white canvas
        h, w = gray.shape
        halftone_image = np.ones((h, w), dtype=np.uint8) * 255  # White background

        # Draw dots
        for y in range(0, h, self.spacing):
            for x in range(0, w, self.spacing):
                intensity = gray[y, x]  # Get pixel brightness (0-255)
                radius = int(
                    (255 - intensity) / 255 * self.dot_size / 2
                )  # Scale dot size

                if radius > 0:
                    cv2.circle(
                        halftone_image, (x, y), radius, (0, 0, 0), -1
                    )  # Black dot

        return halftone_image


class PhotoBooth:
    def __init__(self, button_pin=17, screen_width=800, screen_height=480):
        # Initialize GPIO
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(button_pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        self.button_pin = button_pin

        # Initialize display
        pygame.init()
        pygame.display.init()
        pygame.mouse.set_visible(False)

        self.screen_width = screen_width
        self.screen_height = screen_height
        self.screen = pygame.display.set_mode(
            (screen_width, screen_height),
            pygame.FULLSCREEN | pygame.NOFRAME | pygame.HWSURFACE | pygame.DOUBLEBUF,
        )

        # Initialize camera
        self.picam2 = Picamera2()
        config = self.picam2.create_still_configuration()
        self.picam2.configure(config)

        # Initialize font for countdown
        self.font = pygame.font.Font(None, 200)  # None uses default font

        self.fisheye = FisheyeDistorter()
        self.halftone = HalftoneEffect()

        self.printer = Usb(VENDOR_ID, PRODUCT_ID)

    def opencv_to_pygame(self, opencv_image):
        """Convert OpenCV image (BGR) to PyGame surface (RGB)"""
        resized = cv2.resize(opencv_image, (self.screen_width, self.screen_height))
        flipped = cv2.flip(resized, 0)  # Mirror image
        return pygame.surfarray.make_surface(flipped.swapaxes(0, 1))

    def display_frame(self, frame, overlay_text=None):
        """Display a frame with optional text overlay"""
        frame = cv2.flip(frame, -1)
        frame = cv2.rotate(frame, cv2.ROTATE_180)
        surface = self.opencv_to_pygame(frame)
        self.screen.blit(surface, (0, 0))

        if overlay_text:
            text_surface = self.font.render(overlay_text, True, (255, 0, 0))
            text_rect = text_surface.get_rect(
                center=(self.screen_width / 2, self.screen_height / 2)
            )
            self.screen.blit(text_surface, text_rect)

        # pygame.display.flip()
        pygame.display.update()

    def flash_screen(self):
        """Create a white flash effect"""
        self.screen.fill((255, 255, 255))
        pygame.display.flip()
        time.sleep(0.2)

    def countdown(self):
        """Display 3 second countdown"""
        for i in range(3, 0, -1):
            frame = self.picam2.capture_array()
            self.display_frame(frame, str(i))
            time.sleep(1)

    def run(self):
        """Main program loop"""
        self.picam2.start()
        time.sleep(2)  # Warm-up time
        count = 0
        try:
            last_button_state = GPIO.input(self.button_pin)

            while True:
                # Display live preview
                frame = self.picam2.capture_array()
                # frame = cv2.flip(frame, -1)
                # frame = self.fisheye.apply_fisheye(frame)
                # frame = self.halftone.apply_halftone(frame)
                self.display_frame(frame)

                # Check button state
                button_state = GPIO.input(self.button_pin)
                if button_state and not last_button_state:  # Button pressed
                    # Countdown
                    self.countdown()

                    # Flash and capture
                    # self.flash_screen()
                    photo = self.picam2.capture_array()

                    print(photo.shape)

                    h, w, d = photo.shape

                    photo = cv2.rotate(photo, cv2.ROTATE_90_CLOCKWISE)

                    photo = cv2.resize(photo, (int(h * 300 / w), 300))

                    print(photo.shape)
                    cv2.imwrite("../photos/capture.png", photo)
                    resize_image("../photos/capture.png", "../photos/test_bw.png")
                    self.printer.image(
                        "../photos/test_bw.png",
                        impl="graphics",
                    )

                    import sys

                    sys.exit(0)

                    s = h * h / w
                    print("s", s)
                    p1 = photo[: int(s), :]

                    print("p1 shape", p1.shape)
                    p1 = cv2.resize(p1, photo.shape[:2])
                    print("p1 shape", p1.shape)
                    p2 = photo[int(s) :, :]

                    # import sys
                    # sys.exit(0)
                    for i, x in enumerate([p1, p2]):  # , p2]):

                        cv2.imwrite(f"../photos/p{i}.png", x)
                        resize_image(f"../photos/p{i}.png", f"../photos/p{i}bw.png")
                        print(f"---- photo {i} ----")
                        self.printer.image(
                            f"../photos/p{i}bw.png",
                            impl="graphics",
                        )

                    self.printer.cut()
                    import sys

                    sys.exit(0)

                    # photo = cv2.flip(photo, -1)
                    # photo = self.fisheye.apply_fisheye(photo)
                    self.printer.set(align="center")
                    self.printer.text("* * * * * * * * * * * * * *\n")
                    # self.printer.text("*     Howdy cowboy        *\n")
                    self.printer.text("*     April 19, 2025      *\n")
                    self.printer.text("* * * * * * * * * * * * * *\n\n")
                    cv2.imwrite("../photos/capture.png", photo)
                    resize_image("../photos/capture.png", "../photos/test_bw.png")
                    time.sleep(3)
                    print("---- photo 1 ----")
                    self.printer.image(
                        "../photos/test_bw.png",
                        impl="graphics",
                    )

                    # self.printer.cut()
                    # print("---- photo 2 ----")
                    # time.sleep(3)
                    # self.printer.text("* * * * * * * * * * * * * *\n\n")
                    self.printer.image(
                        "../photos/test_bw.png",
                        impl="graphics",
                    )
                    self.printer.image(
                        "../photos/test_bw.png",
                        impl="graphics",
                    )
                    self.printer.image(
                        "../photos/test_bw.png",
                        impl="graphics",
                    )  # print("---- photo 3 ----")
                    # time.sleep(3)
                    # self.printer.image("../photos/test_bw.png",
                    #  impl='graphics',
                    #  )

                    print("---- cut ----")
                    time.sleep(3)
                    self.printer.cut()

                    # Display captured photo for 3 seconds
                    self.display_frame(photo)
                    time.sleep(3)
                    # count += 1
                    # if count == 1:
                    #     break

                last_button_state = button_state
                time.sleep(0.01)  # Small delay to prevent CPU overhead

        except KeyboardInterrupt:
            print("\nProgram stopped by user")
        finally:
            self.cleanup()

    def cleanup(self):
        """Clean up resources"""
        self.picam2.stop()
        GPIO.cleanup()
        pygame.quit()


if __name__ == "__main__":
    booth = PhotoBooth()
    booth.run()
