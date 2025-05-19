import pytest

import cv2

from pathlib import Path

from omegaconf import DictConfig

from src.lo_photo import Printer

from hydra import initialize, compose

def test_print_photo():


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






    


    
