"""
Helper functions
"""

import cv2
import numpy as np
from omegaconf import DictConfig
from PIL import Image


def clean_png_for_opencv(png_path: str) -> cv2.Mat:
    """
    Get PNG with alpha channel.
    """
    img = Image.open(png_path)
    img = img.convert("RGBA")  # Ensure it has alpha if needed

    return cv2.cvtColor(np.array(img), cv2.COLOR_RGBA2BGRA)


def hexadecimal_to_int(hexadecimal: str) -> int:
    """
    Convert hexadecimal string to int
    """
    return int(hexadecimal, 16)


def resize_image_pillow(image: Image, width: int) -> Image:
    """
    Resize Pillow image
    """
    aspect_ratio = image.height / image.width
    new_height = int(width * aspect_ratio)

    image_resized = image.resize((width, new_height), Image.LANCZOS)
    return image_resized


def resize_image_cv2(image: cv2.Mat, width: int) -> cv2.Mat:
    """
    Resize CV2 image
    """
    aspect_ratio = image.shape[0] / image.shape[1]
    new_height = int(width * aspect_ratio)

    image_resized = cv2.resize(image, (width, new_height))
    return image_resized
