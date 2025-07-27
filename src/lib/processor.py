import cv2
from omegaconf import DictConfig, OmegaConf 

from .helpers import *
import pygame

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

        self.overlay_image = clean_png_for_opencv(self._cfg.overlay_image)
        self.overlay_image = cv2.rotate(self.overlay_image, cv2.ROTATE_90_COUNTERCLOCKWISE)
        self.overlay_image = cv2.resize(self.overlay_image,
                                        (self._cfg.width, self._cfg.height))


    def process(self, frame, get_cv2=False):
       
        # resize to display
        frame = cv2.resize(frame, (self._cfg.width, self._cfg.height))


        # overlay image
        print("image", frame.shape)
        print("overlay", self.overlay_image.shape)
        print("-----")

        mask = self.overlay_image[:,:,3] == 0
        self.overlay_image[mask, :3] = frame[mask, :]
        frame = self.overlay_image[:,:,:3]

        if get_cv2:
            frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)

            return frame


        # rotate
        surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))

        return surface



    def image_logic(self, image: cv2.Mat, cfg: DictConfig | None) -> cv2.Mat:

        def im_op(frame):
            if (np.mean(frame) < (255 //2)):
                return (255 - frame) // 2 + frame
            
            return frame // 2
            # return frame //  2

        if cfg is None:
            return image

        for c in cfg:
            im_log = cv2.imread(c.path) #, cv2.IMREAD_UNCHANGED)

            im_log = resize_image_cv2(im_log, c.width)

            if c.get("crop"):
                im_log = self.crop(im_log, c.crop)

            print(" c.width",  c.width)
            if c.get("flip"):
                if c.get("vertical", False) and c.get("horizontal", False):
                    im_log = cv2.flip(im_log, -1)
                elif c.flip.get("vertical", False):
                    im_log = cv2.flip(im_log, 0)
                elif c.flip.get("horizontal", False):
                    im_log = cv2.flip(im_log, 1)
            mask = im_log == c.remove

            if c.x < 0 and c.y < 0:
                image[c.y - im_log.shape[0] + 1 : image.shape[0], c.x - im_log.shape[1] + 1 : image.shape[1]][mask] = \
                    im_op(image[c.y - im_log.shape[0] + 1 : image.shape[0], c.x - im_log.shape[1] + 1 : image.shape[1]][mask])
            elif c.x < 0:
                image[c.y : c.y + im_log.shape[0], c.x - im_log.shape[1] + 1 : image.shape[1]][mask] = \
                    im_op(image[c.y : c.y + im_log.shape[0], c.x - im_log.shape[1] + 1 : image.shape[1]][mask])
            elif c.y < 0:
                image[c.y - im_log.shape[0] + 1 : image.shape[0], c.x : c.x + im_log.shape[1]][mask] = \
                    im_op(image[c.y - im_log.shape[0] + 1 : image.shape[0], c.x : c.x + im_log.shape[1]][mask])
            else:
                image[c.y : c.y + im_log.shape[0], c.x : c.x + im_log.shape[1]][mask] = \
                    im_op(image[c.y : c.y + im_log.shape[0], c.x : c.x + im_log.shape[1]][mask])

        return image


    def add_images(self, image: cv2.Mat, cfg: DictConfig | None) -> cv2.Mat:

        if cfg is None:
            return image
        
        for c in cfg:
            overlay = process_image(c)
            overlay = resize_image_cv2(overlay, c.width)

            new_img = np.ones([max(c.y + overlay.shape[0], image.shape[0]), max(c.x + overlay.shape[1], image.shape[1]), 3], dtype=np.uint8) * 255
            
            # cv2.imshow("new_img", new_img)
            new_img[:image.shape[0], :image.shape[1], :] = image[:image.shape[0], :image.shape[1], :] 
            # cv2.imshow("new_img 2", new_img)
            # overlay = cv2.imread(c.path, cv2.IMREAD_UNCHANGED)

            mask = overlay[:, :, 3] > 0

            print("overlay shape:", overlay.shape)
            print("mask shape:", mask.shape)
            print("image shape:", image.shape)



            new_img[c.y : c.y + overlay.shape[0], c.x : c.x + overlay.shape[1]][mask] = (
                overlay[:, :, :3][mask]
            )

            image = new_img
            # print("image shape", image.shape)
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
            height = image.shape[0] if cfg.get("height") is None else cfg.y + cfg.height
            width = image.shape[1] if cfg.get("width") is None else cfg.x + cfg.width
            return image[cfg.y : height, cfg.x : width]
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
