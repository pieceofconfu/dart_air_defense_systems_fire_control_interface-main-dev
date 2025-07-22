from handler.target_detection_handler.target_detection_handler import ITargetDetectionHandler
from services.main_controller_service import IMainController
from services.movement_service import IMovementService
from image_processing.target_detection_stage2 import TargetDetectionStage2
from services.logger_service import ILoggerService
from services.fire_service import IFireService
import time
import cv2

class TargetDetection2Handler(ITargetDetectionHandler):
    def __init__(self, stage2_instance, logger_service: ILoggerService, movement_service: IMovementService, main_controller_service: IMainController, target_detection: TargetDetectionStage2, fire_service: IFireService):
        self.target_detection = target_detection
        self.temp_target_baloon_list = []
        self.target_baloon_list = []
        self.logger_service = logger_service
        self.movement_service = movement_service
        self.main_controller_service = main_controller_service
        self.fire_service = fire_service

    def handle(self, frame):
        self.temp_target_baloon_list.clear()
        self.main_controller_service.set_target_detection(self.target_detection)

        balloons = self.target_detection.detect(frame)
        for balloon in balloons:
            if balloon.locked_id is not None:
                self.add_to_target_list(balloon)
                print(f"{len(self.target_baloon_list)} balon tespit edildi.")

        new_ids = set(balloon.locked_id for balloon in self.temp_target_baloon_list)
        self.target_baloon_list = [balloon for balloon in self.target_baloon_list if balloon.locked_id in new_ids]

        if len(self.target_baloon_list) > 0:
            self.logger_service.add_log(f"{str(len(self.target_baloon_list))} adet hedef bulundu.")
            self.logger_service.add_log("Yönlendiriliyor...")
            self.target_baloon_list.sort(key=lambda balloon: balloon.score(), reverse=True)
            self.movement_service.move_to_balloon(self.target_baloon_list[0])

            cv2.rectangle(frame, (int(self.target_baloon_list[0].x1), int(self.target_baloon_list[0].y1)), (int(self.target_baloon_list[0].x2), int(self.target_baloon_list[0].y2)), (155, 155, 155), 2)

            if(self.center_empty(self.target_baloon_list[0], frame)):
                self.fire_service.fire_on()
            else:
                
                self.fire_service.fire_off()

        else:
            # self.movement_service.dont_move()
            self.movement_service.turn_to_home()
            self.movement_service.dont_move()
            self.logger_service.add_log("Hedef aranıyor..")
