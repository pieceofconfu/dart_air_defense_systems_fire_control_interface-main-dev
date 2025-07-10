from injector import singleton, inject
from services.system_service import ISystemService
from services.camera_service import ICameraService
from services.find_target_service import IFindTargetService
from services.logger_service import ILoggerService

@singleton
class SystemManager(ISystemService):
    @inject
    def __init__(
        self,
        camera_service: ICameraService,
        find_target_service: IFindTargetService,
        logger_service: ILoggerService
    ):
        self.initialized = True
        self.status = False
        self.camera_service = camera_service
        self.find_target_service = find_target_service
        self.logger_service = logger_service
    
    def turn_on(self):
        self.status = True
        self.logger_service.add_log("Sistem başlatılıyor..")
    
    def turn_off(self):
        self.status = False
        self.camera_service.release()
        self.find_target_service.turn_off()
        self.logger_service.add_log("Sistem kapatılıyor..")
    
    def get_status(self):
        return self.status 