from handler.joystick_control_handler import JoystickControlHandler
from handler.target_detection_handler.target_detection_3_handler import TargetDetection3Handler
from handler.engagement_check_handler import EngagementCheckHandler

class Stage3StateHandler:
    def __init__(self, joystick_handler: JoystickControlHandler, engagement_handler: EngagementCheckHandler, target_handler: TargetDetection3Handler):
        self.joystick_handler = joystick_handler
        self.engagement_handler = engagement_handler
        self.target_handler = target_handler

    def handle(self, frame, is_finding_target):
        self.joystick_handler.handle(frame)

        if not is_finding_target:
            return

        if not self.engagement_handler.handle(frame):
            return

        self.target_handler.handle(frame)
