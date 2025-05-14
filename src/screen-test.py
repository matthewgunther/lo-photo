#!/home/mjg/dev/lo-photo/.venv/bin/python3


import cv2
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
        opencv_image = cv2.resize(opencv_image, (self.screen_width, self.screen_height))
        
        # Convert BGR to RGB
        rgb_image = cv2.cvtColor(opencv_image, cv2.COLOR_BGR2RGB)
        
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

# Example usage
def main():
    # Initialize the display
    display = FullscreenDisplay()
    
    # Load or create your OpenCV image
    # For this example, let's create a gradient image
    gradient = np.zeros((480, 800, 3), dtype=np.uint8)
    for i in range(800):
        gradient[:, i] = [i % 256, (i + 85) % 256, (i + 170) % 256]
    
    try:
        while True:
            # Display the image
            display.display_image(gradient)
            
            # Check for quit event
            for event in pygame.event.get():
                if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_q
                ):
                    raise KeyboardInterrupt
            
    except KeyboardInterrupt:
        # Clean up
        display.cleanup()

if __name__ == "__main__":
    main()
