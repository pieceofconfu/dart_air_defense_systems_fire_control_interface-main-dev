# services/publisher_service.py
from abc import ABC, abstractmethod

class IPublisherService(ABC):
    @abstractmethod
    def send_data_poss(self, x: int, y: int):
        pass

    @abstractmethod
    def send_data_pos(self, baloon):
        pass

    @abstractmethod
    def send_data_shot(self, shot: int):
        pass

    @abstractmethod
    def send_engagement_direction(self, mod_rotation: str):
        pass
    
    @abstractmethod
    def get_emergency_button_data(self, button_data):
        pass
    
    @abstractmethod
    def get_button1_data(self, button_data):
        pass
    
    @abstractmethod
    def get_button2_data(self, button_data):
        pass
    
    @abstractmethod
    def get_button3_data(self, button_data):
        pass
    
    @abstractmethod
    def get_button4_data(self, button_data):
        pass
