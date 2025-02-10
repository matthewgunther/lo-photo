#!/home/mjg/dev/lo-photo/.venv/bin/python3

from picamera2 import Picamera2
import cv2
import time


import numpy as np
from screeninfo import get_monitors
import pygame

class FullscreenDisplay:
    def __init__(self):
        # Initialize Pygame for fullscreen display
        pygame.init()
        pygame.display.init()
        
        # Get the display resolution
        self.screen_width = 800  # Your display's width
        self.screen_height = 480  # Your display's height
        
        # Set up fullscreen display
        self.screen = pygame.display.set_mode(
            (self.screen_width, self.screen_height),
            pygame.FULLSCREEN | pygame.NOFRAME | pygame.HWSURFACE | pygame.DOUBLEBUF
        )
        
        # Hide the cursor
        pygame.mouse.set_visible(False)

    def opencv_to_pygame(self, opencv_image):
        """Convert OpenCV image (BGR) to PyGame surface (RGB)"""
        # Ensure image is exactly screen size
        rgb_image = cv2.resize(opencv_image, (self.screen_width, self.screen_height))
        
        # Convert BGR to RGB
        # rgb_image = cv2.cvtColor(opencv_image, cv2.COLOR_BGR2RGB)
      
        # Create PyGame surface
        pygame_surface = pygame.surfarray.make_surface(rgb_image.swapaxes(0, 1))
        return pygame_surface

    def display_image(self, image):
        """Display an OpenCV image fullscreen"""
        # Convert and display the image
        pygame_surface = self.opencv_to_pygame(image)
        self.screen.blit(pygame_surface, (0, 0))
        pygame.display.flip()

    def cleanup(self):
        """Clean up PyGame resources"""
        pygame.quit()





def main():
    

    display = FullscreenDisplay()

    # Create and configure the Picamera2 object for still image capture
    picam2 = Picamera2()
    config = picam2.create_still_configuration()  # For capturing a still image
    picam2.configure(config)

    # Start the camera
    picam2.start()

    time.sleep(2)

    total_s = 10
    fps = 30
    wait = fps ** -1

    for x in range(fps * total_s):
        # Capture an image as a NumPy array (compatible with OpenCV)
        frame = picam2.capture_array()


        # # Save the image
        # cv2.imwrite("captured_image.jpg", frame)

        # (Optional) Display the image
        # cv2.imshow("Captured Image", frame)
        # cv2.waitKey(1000)
        

        # scaled = cv2.resize(frame, (800, 480))
        
        scaled = cv2.flip(frame, 1)
        display.display_image(scaled)

        time.sleep(wait)

    # cv2.destroyAllWindows()

    # Stop the camera
    picam2.stop()

    display.cleanup()

if __name__ == "__main__":
    main()
