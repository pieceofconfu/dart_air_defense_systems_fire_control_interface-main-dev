from injector import singleton
from services.fire_service import IFireService
from services.logger_service import ILoggerService
from injector import Injector, singleton, inject
from services.publisher_service import IPublisherService
from services.movement_service import IMovementService

@singleton
class FireManager(IFireService):
    vertical_zones = []
    horizontal_zones = []

    @inject
    def __init__(self, publisher: IPublisherService, logger_service: ILoggerService, movement_service: IMovementService):
        self.publisher = publisher
        self.logger_service = logger_service
        self.movement_service = movement_service
        self.control_type = "joystick"

    def is_in_restricted_area(self) -> bool:

        for start, end in self.horizontal_zones:
            if start <= self.movement_service.current_x <= end:
                return True
            
        for start, end in self.vertical_zones:
            if start <= self.movement_service.current_y <= end:
                return True
            
        return False
    
    def fire_on(self):
        if not self.is_in_restricted_area():
            self.logger_service.add_log("Atış modu başlatılıyor..")
            self.publisher.send_data_shot(1)
        else:
            self.fire_off()

    def fire_off(self):
        self.logger_service.add_log("Atış modu kapalı..")
        self.publisher.send_data_shot(0)

    def fire_with_control_button(self):
        pass

    def get_control_type(self):
        return self.control_type

    def set_horizontal_zone(self, zone: str):
        if zone == '':
            self.horizontal_zones = []
            return
        
        z = zone.replace(" ", "")
        parts = z.split(',')
        ranges = [tuple(map(int, part.split('-'))) for part in parts]
        self.horizontal_zones = ranges

    def set_vertical_zone(self, zone: str):
        if zone == '':
            self.vertical_zones = []
            return
        
        z = zone.replace(" ", "")
        parts = z.split(',')
        ranges = [tuple(map(int, part.split('-'))) for part in parts]
        self.vertical_zones = ranges