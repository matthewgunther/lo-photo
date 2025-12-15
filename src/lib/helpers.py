import cv2
import numpy as np
from omegaconf import DictConfig
from PIL import Image

# helpers


def resize_image_pillow(image: Image, width: int) -> Image:
    aspect_ratio = image.height / image.width
    new_height = int(width * aspect_ratio)

    image_resized = image.resize((width, new_height), Image.LANCZOS)
    return image_resized


def resize_image_cv2(image: cv2.Mat, width: int) -> cv2.Mat:
    aspect_ratio = image.shape[0] / image.shape[1]
    new_height = int(width * aspect_ratio)

    print(width, )

    image_resized = cv2.resize(image, (width, new_height))
    return image_resized


def clean_png_for_opencv(png_path):
    img = Image.open(png_path)
    img = img.convert("RGBA")  # Ensure it has alpha if needed
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGBA2BGRA)
