#!/usr/bin/env python3

"""
Main function to run photo booth
"""

import hydra
from omegaconf import DictConfig

from controller import Controller
from state_machine import LoPhotoStateMachine


@hydra.main(version_base=None, config_path="../cfg", config_name="main_cfg")
def main(cfg: DictConfig) -> None:
    """
    Main function construct controller and start state machine
    """
    try:
        controller = Controller(cfg)
        LoPhotoStateMachine(controller)
    except KeyboardInterrupt:
        print("Interrupt signal received")


if __name__ == "__main__":
    main()
