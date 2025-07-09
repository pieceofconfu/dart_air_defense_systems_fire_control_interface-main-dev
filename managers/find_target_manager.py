from injector import singleton, inject
from services.find_target_service import IFindTargetService
from services.logger_service import ILoggerService

@singleton
class FindTargetManager(IFindTargetService):
    @inject
    def __init__(self, logger_service: ILoggerService):
        self.initialized = True
        self.status = False
        self._logger_service = logger_service
    
    def turn_on(self):
        self.status = True
        self._logger_service.add_log("Hedefi arama aktif")
    
    def turn_off(self):
        self.status = False
        self._logger_service.add_log("Hedefi bulma kapalı")
    
    def get_status(self):
        return self.status 