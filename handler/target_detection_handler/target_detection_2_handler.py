from handler.stage_handler.i_stage_state_handler import IStageStateHandler
from services.main_controller_service import IMainController
from services.movement_service import IMovementService
from image_processing.target_detection_stage2 import TargetDetectionStage2
from services.logger_service import ILoggerService
from util.comm_class import Publisher

class TargetDetection2Handler(IStageStateHandler):
    def __init__(self, stage2_instance, logger_service: ILoggerService, movement_service: IMovementService, main_controller_service: IMainController, target_detection: TargetDetectionStage2):
        self.stage = stage2_instance
        self.target_detection = target_detection
        self.temp_target_baloon_list = []
        self.target_baloon_list = []
        self.logger_service = logger_service
        self.movement_service = movement_service
        self.main_controller_service = main_controller_service
        self.publisher = Publisher()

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
            self.fire_algorithm()
            self.logger_service.add_log(f"{str(len(self.target_baloon_list))} adet hedef bulundu.")

            self.target_baloon_list.sort(key=lambda balloon: balloon.score(), reverse=True) # balloon sorting

            self.logger_service.add_log("Yönlendiriliyor...")

            for balloon in self.target_baloon_list:
                self.movement_service.move_to_balloon(balloon)
                self.logger_service.add_log(f"Atış gerçekleştirildi, ({balloon.detected_label})")

        else:
            self.logger_service.add_log("Hedef aranıyor..")


    
    
    def add_to_target_list(self, new_balloon):
        self.temp_target_baloon_list.append(new_balloon)
        for balloon in self.target_baloon_list:
            if balloon.locked_id == new_balloon.locked_id:
                #balloon = new_balloon
                self.target_baloon_list.remove(balloon)
                self.target_baloon_list.append(new_balloon)
                return
        self.target_baloon_list.append(new_balloon)

    def fire_algorithm(self):
        self.shot = 0
        self.publisher.send_data_shot(self.shot)
        # self.balloon_sorting_algorithm()
        for balloon in self.target_baloon_list:
            while not self.center_empty(balloon):
                # QtWidgets.QApplication.processEvents()
                self.shot = 1
                self.publisher.send_data_shot(self.shot)
                break
            if self.center_empty(balloon):  
                self.shot = 0
                self.publisher.send_data_shot(self.shot)
                        
        
    def center_empty(self, baloon, frame_width=1920, frame_height=1080, threshold_x=30, threshold_y=30):
##
        frame_center_x = frame_width // 2
        frame_center_y = frame_height // 2
        self.frame_center_x = frame_center_x
        self.frame_center_y = frame_center_y
        target_x = int((baloon.x1 + baloon.x2) / 2)
        target_y = int((baloon.y1 + baloon.y2) / 2)
        x_diff = abs(target_x - frame_center_x)
        y_diff = abs(target_y - frame_center_y)
        return not (x_diff <= threshold_x and y_diff <= threshold_y)
