from model.balloon import Balloon
from util.comm_class import Publisher
from injector import singleton
from services.movement_service import IMovementService

@singleton
class MovementManager(IMovementService):
    PROHIBITED_ZONE_MIN_X_DEGREE = 0
    PROHIBITED_ZONE_MAX_X_DEGREE = 360
    PROHIBITED_ZONE_MIN_Y_DEGREE = 0
    PROHIBITED_ZONE_MAX_Y_DEGREE = 270

    def __init__(self, publisher: Publisher):
        self.current_x = 0
        self.current_y = 0
        self.publisher = publisher

    def is_in_restricted_area(self, dx: int, dy: int) -> bool:
        if (self.PROHIBITED_ZONE_MIN_X_DEGREE < self.current_x + dx < self.PROHIBITED_ZONE_MAX_X_DEGREE):
            return True
        if (self.PROHIBITED_ZONE_MIN_Y_DEGREE < self.current_y + dy < self.PROHIBITED_ZONE_MAX_Y_DEGREE):
            return True
        return False

    def move(self, joystick_x: int, joystick_y: int):
        if 0 <= self.current_x <= 360:
            self.current_x += int((joystick_x - 49) / 10)
        if 0 <= self.current_y <= 360:
            self.current_y += int((joystick_y - 49) / 10)
        self.current_x = max(0, min(360, self.current_x))
        self.current_y = max(0, min(360, self.current_y))
        self.publisher.send_data_poss(self.current_x, self.current_y)

    def move_to_region(self, region):
        # Implement region logic as needed
        pass

    def move_to_balloon(self, balloon: Balloon):
        self.current_x = balloon.get_degree_x()
        self.current_y = balloon.get_degree_y()
        self.publisher.send_data_pos(balloon) 