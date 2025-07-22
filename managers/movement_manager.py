from model.balloon import Balloon
from injector import singleton
from services.movement_service import IMovementService
from services.publisher_service import IPublisherService
from injector import inject

@singleton
class MovementManager(IMovementService):
    """ 0 İLE 360 AYNI ANDA ALT VE ÜST SINIR OLAMAZ SAKIN YAPMA """
    PROHIBITED_ZONE_MIN_X_DEGREE = 49
    PROHIBITED_ZONE_MAX_X_DEGREE = 319
    
    PROHIBITED_ZONE_MIN_Y_DEGREE = 30
    PROHIBITED_ZONE_MAX_Y_DEGREE = 90

    vertical_zones = []
    horizontal_zones = []
    
    @inject
    def __init__(self, publisher: IPublisherService):
        self.current_x = 0 #184
        self.current_y = 0 #60
        self.publisher = publisher
        self.active = True
    
    def is_in_restricted_area_x(self, new_x: int) -> bool:
        new_x = self.normalize_degree(new_x)
        min_x = self.normalize_degree(self.PROHIBITED_ZONE_MIN_X_DEGREE)
        max_x = self.normalize_degree(self.PROHIBITED_ZONE_MAX_X_DEGREE)
        return not self.is_in_wrapped_range(new_x, min_x, max_x)

    def is_in_restricted_area_y(self, new_y: int) -> bool:
        new_y = self.normalize_degree(new_y)
        min_y = self.normalize_degree(self.PROHIBITED_ZONE_MIN_Y_DEGREE)
        max_y = self.normalize_degree(self.PROHIBITED_ZONE_MAX_Y_DEGREE)
        return not self.is_in_wrapped_range(new_y, min_y, max_y)

    
    def get_next_valid_x(self, desired_x: int) -> int:
        desired_x = self.normalize_degree(desired_x)
        min_x = self.normalize_degree(self.PROHIBITED_ZONE_MIN_X_DEGREE)
        max_x = self.normalize_degree(self.PROHIBITED_ZONE_MAX_X_DEGREE)

        if self.is_in_wrapped_range(desired_x, min_x, max_x):
            return desired_x

        # Hedef yasaklı alandaysa, güvenli sınıra yönlendir
        if self.current_x < desired_x:
            return self.normalize_degree(min_x)
        else:
            return self.normalize_degree(max_x)

    def get_next_valid_y(self, desired_y: int) -> int:
        desired_y = self.normalize_degree(desired_y)
        min_y = self.normalize_degree(self.PROHIBITED_ZONE_MIN_Y_DEGREE)
        max_y = self.normalize_degree(self.PROHIBITED_ZONE_MAX_Y_DEGREE)

        if self.is_in_wrapped_range(desired_y, min_y, max_y):
            return desired_y

        if self.current_y < desired_y:
            return self.normalize_degree(min_y)
        else:
            return self.normalize_degree(max_y)

    # def move(self, joystick_x: int, joystick_y: int):
    #     if not self.active:
    #         return

    #     delta_x = int((joystick_x - 49) / 10)
    #     delta_y = int((joystick_y - 49) / 10)

    #     desired_x = self.normalize_degree(self.current_x + delta_x)
    #     desired_y = self.normalize_degree(self.current_y + delta_y)

    #     # Yasaklı bölge kontrolü (sabit + dinamik)
    #     if (self.is_in_restricted_area_x(desired_x) or
    #         self.is_in_dynamic_restricted_x(desired_x) or
    #         self.is_in_restricted_area_y(desired_y) or
    #         self.is_in_dynamic_restricted_y(desired_y)):
    #         return  # Hareket engellendi

    #     self.current_x = desired_x
    #     self.current_y = desired_y

    #     self.publisher.send_data_poss(self.current_x, self.current_y)
    
    def move(self, joystick_x: int, joystick_y: int):
        if not self.active:
            return

        delta_x = int((joystick_x - 49) / 10)
        delta_y = int((joystick_y - 49) / 10)

        tentative_x = self.normalize_degree(self.current_x + delta_x)
        tentative_y = self.normalize_degree(self.current_y + delta_y)

        # X ekseni yasaklı alan kontrolü
        if delta_x != 0:
            if not self.is_in_wrapped_range(tentative_x, 
                                        self.normalize_degree(self.PROHIBITED_ZONE_MIN_X_DEGREE),
                                        self.normalize_degree(self.PROHIBITED_ZONE_MAX_X_DEGREE)) \
            or self.is_in_dynamic_restricted_x(tentative_x):
                # Yasak alana girmeye çalışıyorsa sınırda tut
                tentative_x = self.get_next_valid_x(tentative_x)
                delta_x = 0  # Hareket iptal edildi ama açı güncellendi

        # Y ekseni yasaklı alan kontrolü
        if delta_y != 0:
            if not self.is_in_wrapped_range(tentative_y, 
                                        self.normalize_degree(self.PROHIBITED_ZONE_MIN_Y_DEGREE),
                                        self.normalize_degree(self.PROHIBITED_ZONE_MAX_Y_DEGREE)) \
            or self.is_in_dynamic_restricted_y(tentative_y):
                tentative_y = self.get_next_valid_y(tentative_y)
                delta_y = 0

        # Güncel açıları güncelle
        self.current_x = tentative_x
        self.current_y = tentative_y

        # Hareket varsa publish et
        if delta_x != 0 or delta_y != 0:
            self.publisher.send_data_poss(self.current_x, self.current_y)
        else:
            # Hareket yoksa da yayınlama yapabilirsin istersen (örneğin sınırda sabit kaldığında)
            # self.publisher.send_data_poss(self.current_x, self.current_y)
            pass
        
    def move_to_region(self, region):
        # Implement region logic as needed
        pass

    def move_to_balloon(self, balloon: Balloon):
        self.current_x = balloon.get_degree_x()
        self.current_y = balloon.get_degree_y()
        self.publisher.send_data_pos(balloon) 
        
    def dont_move(self):
        self.publisher.send_data_poss(0,0)
    def turn_to_home(self):
        self.publisher.send_data_poss(720,720)

    def is_active(self):
        return self.active
    
    def start_joystick_movement(self):
        self.active = True

    def stop_joystick_movement(self):
        self.active = False

    def set_horizontal_zone(self, zone: str):
        if zone == '':
            self.horizontal_zones = []
            return
        
        z = zone.replace(" ", "")
        parts = z.split(',')
        ranges = [tuple(map(int, part.split('/'))) for part in parts]
        self.horizontal_zones = ranges

    def set_vertical_zone(self, zone: str):
        if zone == '':
            self.vertical_zones = []
            return
        
        z = zone.replace(" ", "")
        parts = z.split(',')
        ranges = [tuple(map(int, part.split('/'))) for part in parts]
        self.vertical_zones = ranges

    def normalize_degree(self, degree: int) -> int:
        """Normalize any degree into the 0-359 range."""
        return degree % 360

    def is_in_wrapped_range(self, value: int, start: int, end: int) -> bool:
        """Check if a value is within a wrapped range like 330-30."""
        if start <= end:
            return start <= value <= end
        else:
            return value >= start or value <= end
        
    def is_in_dynamic_restricted_x(self, x: int) -> bool:
        x = self.normalize_degree(x)
        for start, end in self.horizontal_zones:
            if self.is_in_wrapped_range(x, self.normalize_degree(start), self.normalize_degree(end)):
                return True
        return False

    def is_in_dynamic_restricted_y(self, y: int) -> bool:
        y = self.normalize_degree(y)
        for start, end in self.vertical_zones:
            if self.is_in_wrapped_range(y, self.normalize_degree(start), self.normalize_degree(end)):
                return True
        return False
