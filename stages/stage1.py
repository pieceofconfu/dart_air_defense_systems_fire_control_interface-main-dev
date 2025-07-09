from injector import inject
from stages.base_stage import BaseStage
from PyQt5.QtGui import QImage, QPixmap
from services.camera_service import ICameraService
from services.system_service import ISystemService
from services.find_target_service import IFindTargetService
from services.mode_service import IModeService
from services.logger_service import ILoggerService
from ui_updaters.stage1_ui_updater import Stage1UiUpdater
from image_processing.target_detection_stage1 import TargetDetectionStage1
from services.joystick_service import IJoystickService
from services.movement_service import IMovementService
from services.main_controller_service import IMainController
from handler.stage_handler.stage_1_state_handler import Stage1StateHandler
from handler.joystick_control_handler import JoystickControlHandler
from handler.target_detection_handler.target_detection_1_handler import TargetDetection1Handler
from util.comm_class import Publisher

class Stage1(BaseStage):

    @inject
    def __init__(
        self,
        camera_service: ICameraService,
        system_service: ISystemService,
        find_target_service: IFindTargetService,
        mode_service: IModeService,
        logger_service: ILoggerService,
        target_detection: TargetDetectionStage1,
        joystick_service: IJoystickService,
        movement_service: IMovementService,
        main_controller_service: IMainController,
        
    ):
        super().__init__(
            camera_service,
            system_service,
            find_target_service,
            mode_service,
            logger_service,
            joystick_service,
            movement_service,
            main_controller_service,
            
        )
        self.ui_updater = Stage1UiUpdater()
        self.publisher = Publisher()
        self.target_detection = target_detection
        self.state_handler = Stage1StateHandler(
            JoystickControlHandler(self.joystick_service, self.movement_service, self.find_target_service),
            TargetDetection1Handler(self, self.logger_service, self.movement_service, self.main_controller_service, self.target_detection)
        )

    def stage_algorithm(self, frame):

        # if self.joystick_service._running:
        #     self.movement.move(self.joystick_service.get_x(), self.joystick_service.get_y())   

        # if self.find_target_service.get_status():

        #     self.joystick_service.stop()

        #     self.temp_target_baloon_list.clear()

        #     self.main_controller_service.set_target_detection(self.target_detection)
            
        #     balloons = self.target_detection.detect(frame) 

        #     for balloon in balloons:
        #         if balloon.locked_id is not None:
        #             self.add_to_target_list(balloon)
        #             print(str(len(self.target_baloon_list)))

        #     new_ids = set(balloon.locked_id for balloon in self.temp_target_baloon_list)
        #     self.target_baloon_list = [balloon for balloon in self.target_baloon_list if balloon.locked_id in new_ids]

        #     if len(self.target_baloon_list) > 0:
        #         self.logger_service.add_log(f"{str(len(self.target_baloon_list))} adet hedef bulundu.")
        #         self.find_target_service.turn_off()
                
        #     else:
        #         self.logger_service.add_log("Hedef aranıyor..")
        # else:
        #     self.joystick_service.start()

        self.state_handler.handle(
            frame=frame,
            is_finding_target=self.find_target_service.get_status()
        )
        
    def control_button_clicked(self):
        self.publisher.send_data_shot(1)
        self.publisher.send_data_shot(0)
        print("Stage1 fire calisti.")

