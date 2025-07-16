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
from services.fire_service import IFireService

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
        self.ui_updater = Stage1UiUpdater()
        self.target_detection = target_detection
        self.state_handler = Stage1StateHandler(
            JoystickControlHandler(self.joystick_service, self.movement_service, self.find_target_service, self.fire_service),
            TargetDetection1Handler(self, self.logger_service, self.movement_service, self.main_controller_service, self.target_detection),
        )

    def stage_algorithm(self, frame):

        self.state_handler.handle(
            frame=frame,
            is_finding_target=self.find_target_service.get_status()
        )
        
    def control_button_clicked(self):
        # if(self.fire_service.is_fire()):
        #     self.fire_service.fire_off()
        # else:
        #     self.fire_service.fire_on()

        #self.fire_service.fire_with_control_button()
        pass