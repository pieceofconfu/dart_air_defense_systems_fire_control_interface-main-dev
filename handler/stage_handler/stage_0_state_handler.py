from handler.joystick_control_handler import JoystickControlHandler
from handler.target_detection_handler.target_detection_0_handler import TargetDetection0Handler

class Stage0StateHandler:
    def __init__(self, joystick_handler: JoystickControlHandler, target_handler: TargetDetection0Handler):
        self.joystick_handler = joystick_handler
        self.target_handler = target_handler

    def handle(self, frame, is_finding_target):
        self.joystick_handler.handle()
        self.joystick_handler.handle_fire()


        if not is_finding_target:
            return

        self.target_handler.handle(frame)
