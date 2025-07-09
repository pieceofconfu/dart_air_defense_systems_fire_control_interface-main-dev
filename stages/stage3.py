from injector import inject
from stages.base_stage import BaseStage
import time
import threading
from PyQt5.QtWidgets import QApplication, QMessageBox
import sys
from PyQt5.QtGui import QImage, QPixmap
from model.engagement import Engagement
from enum import Enum
from services.camera_service import ICameraService
from services.system_service import ISystemService
from services.find_target_service import IFindTargetService
from services.mode_service import IModeService
from services.logger_service import ILoggerService
from ui_updaters.stage3_ui_updater import Stage3UiUpdater
from image_processing.target_detection_stage3 import TargetDetectionStage3
from services.joystick_service import IJoystickService
from services.movement_service import IMovementService
from services.main_controller_service import IMainController
from handler.stage_handler.stage3_state_handler import Stage3StateHandler
from handler.joystick_control_handler import JoystickControlHandler
from handler.engagement_check_handler import EngagementCheckHandler
from handler.target_detection_handler.target_detection_3_handler import TargetDetection3Handler
from util.qr_detector import ReadQrFromFrame



class Stage3(BaseStage):
    @inject
    def __init__(
        self,
        camera_service: ICameraService,
        system_service: ISystemService,
        find_target_service: IFindTargetService,
        mode_service: IModeService,
        logger_service: ILoggerService,
        target_detection: TargetDetectionStage3,
        joystick_service: IJoystickService,
        movement_service: IMovementService,
        main_controller_service: IMainController
    ):
        super().__init__(
            camera_service,
            system_service,
            find_target_service,
            mode_service,
            logger_service,
            joystick_service,
            movement_service,
            main_controller_service
        )
        
        self.target_detection = target_detection
        self.ui_updater = Stage3UiUpdater()
        self.target_baloon_list = [] # balonların tutulduğu değişken
        self.count_down_timer_thread = None # balon tespit etme threadi
        self.time_count = 5
        self.start_thread = True
        self.continue_detection = True
        self.rules_of_engagement = Engagement("", "")
        self.ui_class = None
        self.state_handler = Stage3StateHandler(
            JoystickControlHandler(self.joystick_service, self.movement_service, self.find_target_service),
            EngagementCheckHandler(self),
            TargetDetection3Handler(self, self.logger_service, self.movement_service)
        )
        
    def stage_algorithm(self, frame):
        self.state_handler.handle(
            frame=frame,
            is_finding_target=self.find_target_service.get_status()
        )

    def control_button_clicked(self):
        pass

    def reset_engagement_clicked(self):
        self.ui_updater.update_target_sought_image("media/dart_logo.png")
        #self.ui_class.target_sought_image.setPixmap(QPixmap())
        self.rules_of_engagement.delete()
        self.logger_service.add_log("Angajman sıfırlandı.")
        
    # angajmanı tespit et
    def get_engagement(self, frame):
        region = self.target_detection.detect_qr(frame)
        if region is None:
            region = ""
    
        shape = self.target_detection.detect_shape(frame)
        if shape is None:
            shape = ""
    
        print("bölge: ", region)
        print("şekil: ", shape)
    
        return Engagement(region, shape)


    def show_message(self):
        msg_box = QMessageBox()
        msg_box.setWindowTitle("ANGAJMAN ONAYI")
        msg_box.setText("Devam etmek istiyor musunuz?"+ str(self.rules_of_engagement.region) + " " + str(self.rules_of_engagement.shape))
        msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        self.logger_service.add_log("Angajmanı onaylıyor musunuz ?: " + self.rules_of_engagement.toString())
        
        result = msg_box.exec_()
        
        if result == QMessageBox.Yes:
            return True
        else:
            return False

    def control_button_clicked(self):
        print("Stage3 fire calisti.")
        
        
        
        
        
        
        
        
        
        
        
        
        
        """ --------------------------------------------------------- """
        
        
        

    