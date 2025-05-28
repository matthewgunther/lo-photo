import RPi.GPIO as GPIO
from omegaconf import DictConfig


class Button:
    """
    Button controller
    """

    def __init__(self, cfg: DictConfig):
        self._cfg = cfg

        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self._cfg.pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    def get_state(self) -> bool:
        return GPIO.input(self._cfg.pin)
