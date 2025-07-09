from injector import singleton
from abc import ABC, abstractmethod

@singleton
class IJoystickService(ABC):
    
    @abstractmethod
    def start(self):
        """Joystick okumayı başlatır."""
        pass

    @abstractmethod
    def stop(self):
        """Joystick okumayı durdurur."""
        pass

    @abstractmethod
    def get_x(self) -> int:
        """Joystick X ekseni değerini döner."""
        pass

    @abstractmethod
    def get_y(self) -> int:
        """Joystick Y ekseni değerini döner."""
        pass

    @abstractmethod
    def is_button_pressed(self) -> bool:
        """Joystick üzerindeki butonun basılı olup olmadığını döner."""
        pass