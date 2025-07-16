from injector import Injector, Module, singleton, Binder, AssistedBuilder
from util.constants import JOYSTICK_PORT

from services.camera_service import ICameraService
from services.system_service import ISystemService
from services.find_target_service import IFindTargetService
from services.mode_service import IModeService
from services.logger_service import ILoggerService
from services.stage_factory_service import IStageFactory
from services.main_controller_service import IMainController
from services.joystick_service import IJoystickService
from services.movement_service import IMovementService
from services.fire_service import IFireService
from services.publisher_service import IPublisherService

from managers.camera_manager import CameraManager
from managers.system_manager import SystemManager
from managers.find_target_manager import FindTargetManager
from managers.mode_manager import ModeManager
from managers.logger_manager import LoggerManager
from managers.stage_factory_manager import StageFactoryManager
from managers.main_controller_manager import MainControllerManager
from managers.joystick_manager import JoystickManager
from managers.movement_manager import MovementManager
from managers.fire_manager import FireManager
from managers.publisher_manager import PublisherManager

from image_processing.target_detection_stage0 import TargetDetectionStage0
from image_processing.target_detection_stage1 import TargetDetectionStage1
from image_processing.target_detection_stage2 import TargetDetectionStage2
from image_processing.target_detection_stage3 import TargetDetectionStage3

#from util.ros_node import ROSNode

class DIModule(Module):
    def configure(self, binder: Binder) -> None:
       
        binder.bind(ICameraService, to=CameraManager, scope=singleton)
        binder.bind(ISystemService, to=SystemManager, scope=singleton)
        binder.bind(IFindTargetService, to=FindTargetManager, scope=singleton)
        binder.bind(IModeService, to=ModeManager, scope=singleton)
        binder.bind(ILoggerService, to=LoggerManager, scope=singleton)
        binder.bind(IStageFactory, to=StageFactoryManager, scope=singleton)
        binder.bind(IMainController, to=MainControllerManager, scope=singleton),
        binder.bind(IJoystickService, to=JoystickManager(port=JOYSTICK_PORT), scope=singleton)
        binder.bind(IMovementService, to=MovementManager, scope=singleton)
        binder.bind(IFireService, to=FireManager, scope=singleton)
        binder.bind(IPublisherService, to=PublisherManager, scope=singleton)

        binder.bind(TargetDetectionStage0, to=TargetDetectionStage0("yolo_models/best.pt"), scope=singleton)
        binder.bind(TargetDetectionStage1, to=TargetDetectionStage1("yolo_models/best.pt"), scope=singleton)
        binder.bind(TargetDetectionStage2, to=TargetDetectionStage2("yolo_models/best.pt"), scope=singleton)
        binder.bind(TargetDetectionStage3, to=TargetDetectionStage3("yolo_models/best.pt", "yolo_models/region.pt", "yolo_models/new_shape.pt", "yolo_models/qr.pt"), scope=singleton),

        #binder.bind(ROSNode, to=ROSNode, scope=singleton)

_injector = None

def get_injector() -> Injector:
    global _injector
    if _injector is None:
        _injector = Injector([DIModule])
    return _injector 