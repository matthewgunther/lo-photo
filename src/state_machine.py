"""
State machine
"""

import sys

from statemachine import State, StateMachine

from controller import Controller


class LoPhotoStateMachine(StateMachine):
    """
    State machine that controls photo booth state
    """

    idle = State("Idle", initial=True)
    countdown = State("Countdown")
    capture = State("Capture")

    capture_requested = idle.to(countdown)
    countdown_done = countdown.to(capture)
    capture_done = capture.to(idle)

    def __init__(self, controller):
        self.controller: Controller = controller
        print("init")
        super().__init__()

    def on_enter_idle(self) -> None:
        """
        Enter idle state
        """
        print("Camera is idle. Waiting for button press...")
        button_is_pressed = self.controller.idle()
        if button_is_pressed:
            # goes through countdown to capture
            self.capture_requested()
        else:
            self.controller.cleanup()
            sys.exit(0)

    def on_enter_countdown(self) -> None:
        """
        Enter countdown state
        """
        print("Countdown started... 3, 2, 1")
        self.controller.countdown()
        self.countdown_done()

    def on_enter_capture(self) -> None:
        """
        Enter capture state
        """
        print("Capturing photo...")
        self.controller.capture()
        self.capture_done()
