"""
Read button state
"""

import RPi.GPIO as GPIO
from omegaconf import DictConfig


class Button:
    """
    Button (pull down)
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self._cfg.pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    def get_state(self) -> bool:
        """
        Get button state. True is ON
        """
        return GPIO.input(self._cfg.pin)
