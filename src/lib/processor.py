import cv2
from omegaconf import DictConfig, OmegaConf 

from .helpers import *


def process_image(c: DictConfig) -> cv2.Mat:

            overlay = clean_png_for_opencv(c.path)
            print("image shape:", overlay.shape)
            overlay = resize_image_cv2(overlay, int(c.width))

            if c.get("crop"):
                overlay = overlay[
                    c.crop.y : c.crop.y + c.crop.get("height", overlay.shape[0]),
                    c.crop.x : c.crop.x + c.crop.get("width", overlay.shape[1]),
                ].copy()
            return overlay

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
            overlay = process_image(c)

            # overlay = cv2.imread(c.path, cv2.IMREAD_UNCHANGED)

            print("overlay shape:", overlay.shape)
            mask = overlay[:, :, 3] > 0

            print(overlay[:, :, 3])

            image[c.y : c.y + overlay.shape[0], c.x : c.x + overlay.shape[1]][mask] = (
                overlay[:, :, :3][mask]
            )

            print("image shape", image.shape)
            # print("image empty", image.empty())

            # from sys import exit
            # exit("done")
        return image

    def transform(self, image: cv2.Mat, cfg: DictConfig | None) -> cv2.Mat:

        if cfg is None:
            return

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
