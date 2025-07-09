from util.comm_class import Publisher
from injector import singleton
from abc import ABC, abstractmethod
from model.balloon import Balloon

@singleton
class IMovementService(ABC):

    @abstractmethod
    def is_in_restricted_area(self, dx: int, dy: int) -> bool:
        """Belirtilen hareketin yasaklı bölgede olup olmadığını kontrol eder."""
        pass

    @abstractmethod
    def move(self, joystick_x: int, joystick_y: int):
        """Joystick girişine göre pozisyonu günceller."""
        pass

    @abstractmethod
    def move_to_region(self, region):
        """Belirli bir bölgeye hareket eder."""
        pass

    @abstractmethod
    def move_to_balloon(self, balloon: Balloon):
        """Balonun konumuna hareket eder."""
        pass