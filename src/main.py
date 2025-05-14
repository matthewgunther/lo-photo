#!/home/mjg/dev/lo-photo/.venv/bin/python3

import os

import hydra
from omegaconf import DictConfig

from lo_photo import LoPhoto

def startup():
    os.environ["DISPLAY"] = ":0"  # Set display to be HDMI output


@hydra.main(version_base=None, config_path="../cfg", config_name="main_cfg")
def main(cfg: DictConfig) -> None:
    startup()

    lp = LoPhoto(cfg)
    lp.run()
    

if __name__ == "__main__":
    main()

