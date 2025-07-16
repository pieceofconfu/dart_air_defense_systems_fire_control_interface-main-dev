from injector import inject
from stages.base_stage import BaseStage
from PyQt5.QtGui import QImage, QPixmap
from services.camera_service import ICameraService
from services.system_service import ISystemService
from services.find_target_service import IFindTargetService
from services.mode_service import IModeService
from services.logger_service import ILoggerService
from ui_updaters.stage0_ui_updater import Stage0UiUpdater
from image_processing.target_detection_stage0 import TargetDetectionStage0
from services.joystick_service import IJoystickService
from services.movement_service import IMovementService
from services.main_controller_service import IMainController
from handler.stage_handler.stage_0_state_handler import Stage0StateHandler
from handler.joystick_control_handler import JoystickControlHandler
from handler.target_detection_handler.target_detection_0_handler import TargetDetection0Handler
from services.fire_service import IFireService

class Stage0(BaseStage):

    @inject
    def __init__(
        self,
        camera_service: ICameraService,
        system_service: ISystemService,
        find_target_service: IFindTargetService,
        mode_service: IModeService,
        logger_service: ILoggerService,
        target_detection: TargetDetectionStage0,
        joystick_service: IJoystickService,
        movement_service: IMovementService,
        main_controller_service: IMainController,
        fire_service: IFireService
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
            fire_service
        )
        self.ui_updater = Stage0UiUpdater()
        self.target_detection = target_detection
        self.state_handler = Stage0StateHandler(
            JoystickControlHandler(self.joystick_service, self.movement_service, self.find_target_service, self.fire_service),
            TargetDetection0Handler(self, self.logger_service, self.movement_service, self.main_controller_service, self.target_detection),
        )

    def stage_algorithm(self, frame):
        
        # self.main_controller_service.set_target_detection(self.target_detection)
        
        # balloons = self.target_detection.detect(frame) 

        # for balloon in balloons:
        #     if balloon.locked_id is not None:
        #         self.add_to_target_list(balloon)
        #         print(str(len(self.target_baloon_list)))

        # if len(self.target_baloon_list) > 0:
        #     self.fire_algorithm()

        self.state_handler.handle(
            frame=frame,
            is_finding_target=self.find_target_service.get_status()
        )
     
    def control_button_clicked(self):
        if(self.fire_service.is_fire()):
            self.fire_service.fire_off()
        else:
            self.fire_service.fire_on()