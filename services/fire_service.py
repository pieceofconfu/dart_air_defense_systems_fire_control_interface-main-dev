from abc import ABC, abstractmethod

class IFireService(ABC):
    @abstractmethod
    def fire_on(self):
        pass

    @abstractmethod
    def fire_with_control_button(self):
        pass

    @abstractmethod
    def fire_off(self):
        pass

    # @abstractmethod
    # def fire_with_control_button(self):
    #     pass
    
    @abstractmethod
    def is_in_restricted_area(self) -> bool:
        pass

    @abstractmethod
    def get_control_type(self):
        pass

    @abstractmethod
    def set_horizontal_zone(self, zone: str):
        pass

    @abstractmethod
    def set_vertical_zone(self, zone: str):
        pass
