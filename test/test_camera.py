import pytest

import cv2

from pathlib import Path

from omegaconf import DictConfig

from src.lo_photo import Printer, Processor

from hydra import initialize, compose


def test_image_overlay():
    
    cfg_printer: DictConfig
    with initialize(config_path="../cfg/printer"):
        cfg_printer = compose(config_name="epson")
    
    cfg_processor: DictConfig
    with initialize(config_path="../cfg/processor"):
        cfg_processor = compose(config_name="gotw")

    
    
    printer = Printer(cfg_printer)

    assert printer.open(), "Printer failed to open"

    im_bw = cv2.imread(Path(__file__).parent / "images" / "bw_test_vert.png")



    assert im_bw.size != 0, "okay"
    print(im_bw.shape)

    processor = Processor(cfg_processor)

    im_bw = processor.add_images(im_bw, cfg_processor.get("images"))







    

    printer.text(" ---- test overlay ----")
    printer.image(im_bw, 600)
    printer.cut()


def test_print_photo():
    return

    print("photo!!")




    
    cfg: DictConfig
    with initialize(config_path="../cfg/printer"):
        cfg = compose(config_name="epson")
    
    print(cfg)
    
    printer = Printer(cfg)

    assert printer.open(), "Printer failed to open"

    im_bw = cv2.imread(Path(__file__).parent / "images" / "bw_test.png")
    assert im_bw.size != 0, "okay"
    print(im_bw.shape)
    

    printer.text("hi")
    printer.image(im_bw, 600)
    printer.text("hi")
    printer.cut()






    


    
