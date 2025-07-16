from abc import ABC, abstractmethod
import cv2
from image_processing.main_controller import MainController
from PyQt5.QtCore import pyqtSignal, QObject
from services.camera_service import ICameraService
from services.system_service import ISystemService
from services.find_target_service import IFindTargetService
from services.mode_service import IModeService
from services.logger_service import ILoggerService
from services.joystick_service import IJoystickService
from services.movement_service import IMovementService
from services.main_controller_service import IMainController
from services.fire_service import IFireService
from injector import inject

class BaseStage(ABC):
    log_signal = pyqtSignal(str) 

    @inject
    def __init__(
        self,
        camera_service: ICameraService,
        system_service: ISystemService,
        find_target_service: IFindTargetService,
        mode_service: IModeService,
        logger_service: ILoggerService,
        joystick_service: IJoystickService,
        movement_service: IMovementService,
        main_controller_service: IMainController,
        fire_service: IFireService
    ):
        self.cv2 = cv2 
        self.camera_service = camera_service
        self.system_service = system_service
        self.find_target_service = find_target_service
        self.mode_service = mode_service
        self.logger_service = logger_service
        self.main_controller_service = main_controller_service
        self.target_baloon_list = []
        self.temp_target_baloon_list = []
        self.joystick_service = joystick_service
        self.movement_service = movement_service
        self.fire_service = fire_service

    @abstractmethod
    def stage_algorithm(self, video_frame_label):
        pass

    def balloon_sorting_algorithm(self, balloon_list):
        self.target_baloon_list.sort(key=lambda balloon: balloon.score(), reverse=True)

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

        self.balloon_sorting_algorithm(self.target_baloon_list)

        self.logger_service.add_log("Yönlendiriliyor...")

        for balloon in self.target_baloon_list:
            self.movement_service.move_to_balloon(balloon)
            self.logger_service.add_log(f"Atış gerçekleştirildi, ({balloon.detected_label})")

    # kaldırılacak
    @abstractmethod
    def control_button_clicked(self):
        self.logger_service.add_log("Atış gerçekleştirildi..")
        print("base stage fire method")

    def center_empty(self, baloon, frame_width=1920, frame_height=1080, threshold_x=30, threshold_y=30):
    ##
        frame_center_x = frame_width // 2
        frame_center_y = frame_height // 2
        self.frame_center_x = frame_center_x
        self.frame_center_y = frame_center_y

        target_x = int((self.target_detector.x1 + self.target_detector.x2) / 2)
        target_y = int((self.target_detector.y1 + self.target_detector.y2) / 2)

        x_diff = abs(target_x - frame_center_x)
        y_diff = abs(target_y - frame_center_y)
        
        return not (x_diff <= threshold_x and y_diff <= threshold_y)

    def move_publish(self):
        #
        x1 = self.target_detector.x1
        x2 = self.target_detector.x2
        y1 = self.target_detector.y1
        y2 = self.target_detector.y2
        self.publisher.send_data_pos(x1, x2, y1, y2)
 