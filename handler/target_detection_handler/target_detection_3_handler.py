from handler.target_detection_handler.target_detection_handler import ITargetDetectionHandler
from services.main_controller_service import IMainController
from services.movement_service import IMovementService
from image_processing.target_detection_stage3 import TargetDetectionStage3
from services.logger_service import ILoggerService
from services.fire_service import IFireService
import cv2

class TargetDetection3Handler(ITargetDetectionHandler):
    def __init__(self, stage3_instance, logger_service: ILoggerService, movement_service: IMovementService, fire_service: IFireService):
        self.stage = stage3_instance
        self.logger_service = logger_service
        self.movement_service = movement_service
        self.fire_service = fire_service

    def handle(self, frame):
        self.stage.main_controller_service.set_target_detection(self.stage.target_detection)

        balloons = self.stage.target_detection.detect(frame)

        if len(balloons) > 0:
            self.movement_service.move_to_region(self.stage.rules_of_engagement.region)
            self.movement_service.move_to_balloon(balloons[0])
            cv2.rectangle(frame, (int(balloons[0].x1), int(balloons[0].y1)), 
                          (int(balloons[0].x2), int(balloons[0].y2)), (155, 155, 155), 2)

            if(self.center_empty(balloons[0], frame)):
                self.fire_service.fire_on()
            else:
                self.fire_service.fire_off()

        else:
            self.logger_service.add_log("Hedef aranıyor..")
            self.stage.ui_updater.update_target_sought_image("media/dart_logo.png")