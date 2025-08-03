"""
Display
"""

import os

import cv2
import pygame
from omegaconf import DictConfig


class Display:
    """
    Display controller
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        if self._cfg.get("environ_display"):
            os.environ["DISPLAY"] = (
                self._cfg.environ_display
            )  # Set display to be HDMI output

        pygame.init()
        pygame.display.init()
        pygame.mouse.set_visible(False)

        self._font = pygame.font.Font(None, 200)  # None uses default font

        self._display = pygame.display.set_mode(
            (self._cfg.width, self._cfg.height),
            pygame.FULLSCREEN | pygame.NOFRAME | pygame.HWSURFACE | pygame.DOUBLEBUF,
        )

    def __del__(self):
        pygame.quit()
        print("Disiplay destructed")

    def show_frame(self, frame: cv2.Mat, text: str = "") -> None:
        """
        Display frame
        """
        # resize to size of display
        frame = cv2.resize(frame, (self._cfg.width, self._cfg.height))
        surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        self._display.blit(surface, (0, 0))

        if text:
            text_surface = self._font.render(text, True, (255, 255, 255))
            text_surface = pygame.transform.rotate(text_surface, 90)
            text_rect = text_surface.get_rect(
                center=(self._cfg.width / 2, self._cfg.height / 2)
            )
            self._display.blit(text_surface, text_rect)

        pygame.display.update()
