"""
Processor
"""

import cv2
import pygame
from omegaconf import DictConfig

from .helpers import *


class Processor:
    """
    Process image
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        self.overlay_image = clean_png_for_opencv(self._cfg.overlay_image)
        self.overlay_image = cv2.rotate(
            self.overlay_image, cv2.ROTATE_90_COUNTERCLOCKWISE
        )
        self.overlay_image = cv2.resize(
            self.overlay_image, (self._cfg.width, self._cfg.height)
        )
        self.overlay_mask = self.overlay_image[:, :, 3] == 0

    def process(self, frame, get_cv2=False) -> cv2.Mat | pygame.Surface:
        """
        Process frame to display/print
        """
        # resize to display
        frame = cv2.resize(frame, (self._cfg.width, self._cfg.height))

        # overlay image
        print("image", frame.shape)
        print("overlay", self.overlay_image.shape)
        print("-----")

        self.overlay_image[self.overlay_mask, :3] = frame[self.overlay_mask, :]
        frame = self.overlay_image[:, :, :3]

        if get_cv2:
            return frame

        surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
        return surface
